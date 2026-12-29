// Off-box rescuer for the trading box (2026-12-29, zuck: "It goes offline I want a thing where it
// doesn't rely on it n can reboot itself").
//
// The box's own task Quant-BoxRecover (ops/box/box_recover.ps1) POSTs /beat every 5 minutes. When
// the beats STOP for SILENT_MIN minutes, the box is too dead to recover itself, so this worker
// restarts the server through the Contabo API (or starts it, if Contabo reports it stopped).
//
// Rails, all enforced here:
//   - nothing happens until the box has beaten at least once (the first beat claims the token:
//     only its SHA-256 is stored; a later beat with another token is refused)
//   - GAP_MIN between restarts, MAX_PER_DAY per rolling 24 h, and MAX_IN_A_ROW restarts with no
//     beat in between, after which it GIVES UP (a reboot is not fixing it; a person must look)
//   - PAUSED=1 stops every restart
//   - the instance is found by the address the box beat from, never a value in the repository
//
// GET /status shows the state (no secrets: ages, verdicts, restart history).

const MIN = 60_000;

export function num(v, d) { const n = Number(v); return Number.isFinite(n) ? n : d; }

// PURE: state + now + env -> { action: "none"|"restart"|"start_or_restart", why, state }
export function decide(state, nowMs, env) {
  const s = { restarts: [], in_a_row: 0, ...state };
  s.restarts = (s.restarts || []).filter((t) => nowMs - t < 24 * 60 * MIN);
  if (!s.last_beat_ms) return { action: "none", why: "NOT_ARMED: no beat yet", state: s };
  const ageMin = (nowMs - s.last_beat_ms) / MIN;
  if (ageMin < num(env.SILENT_MIN, 30)) return { action: "none", why: "OK", state: s };
  if (env.PAUSED === "1") return { action: "none", why: "SILENT but PAUSED", state: s };
  if (s.in_a_row >= num(env.MAX_IN_A_ROW, 3)) return { action: "none", why: `GAVE_UP: ${s.in_a_row} restarts with no beat back`, state: s };
  const last = s.restarts.length ? s.restarts[s.restarts.length - 1] : 0;
  if (last && nowMs - last < num(env.GAP_MIN, 45) * MIN) return { action: "none", why: "SILENT, waiting for the last restart to come back", state: s };
  if (s.restarts.length >= num(env.MAX_PER_DAY, 3)) return { action: "none", why: "SILENT, daily restart budget spent", state: s };
  return { action: "restart", why: `SILENT ${ageMin.toFixed(0)} min`, state: s };
}

export async function sha256hex(text) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// ---------------------------------------------------------------- Contabo API
async function contaboToken(env, fetchFn) {
  const body = new URLSearchParams({
    grant_type: "password", client_id: env.CONTABO_CLIENT_ID, client_secret: env.CONTABO_CLIENT_SECRET,
    username: env.CONTABO_API_USER, password: env.CONTABO_API_PASSWORD,
  });
  const r = await fetchFn("https://auth.contabo.com/auth/realms/contabo/protocol/openid-connect/token",
    { method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" }, body });
  if (!r.ok) throw new Error(`contabo auth HTTP ${r.status}`);
  return (await r.json()).access_token;
}

async function contabo(fetchFn, token, method, path) {
  const r = await fetchFn(`https://api.contabo.com${path}`, {
    method, headers: { authorization: `Bearer ${token}`, "x-request-id": crypto.randomUUID(), "content-type": "application/json" },
    body: method === "POST" ? "{}" : undefined,
  });
  if (!r.ok) throw new Error(`contabo ${method} ${path} HTTP ${r.status}`);
  return r.json();
}

// Every address the instance owns: main IPv4 and IPv6 and any additional IPs. The box may beat
// over IPv6, so the address it beat from is matched against all of them.
export function ipOf(inst) {
  const out = [];
  const add = (x) => { if (Array.isArray(x)) x.forEach(add); else if (x?.ip) out.push(String(x.ip).toLowerCase()); };
  add(inst?.ipConfig?.v4); add(inst?.ipConfig?.v6);
  for (const a of inst?.additionalIps || []) { add(a?.v4); add(a?.v6); }
  return out;
}

// Finds the instance whose IPv4 is the box's, then restarts it (or starts it when stopped).
export async function rescueBox(env, boxIp, fetchFn = fetch) {
  for (const k of ["CONTABO_CLIENT_ID", "CONTABO_CLIENT_SECRET", "CONTABO_API_USER", "CONTABO_API_PASSWORD"]) {
    if (!env[k]) throw new Error(`secret ${k} not set`);
  }
  const token = await contaboToken(env, fetchFn);
  const list = await contabo(fetchFn, token, "GET", "/v1/compute/instances?size=100");
  const inst = (list.data || []).find((i) => ipOf(i).includes(String(boxIp || "").toLowerCase()));
  if (!boxIp || !inst) throw new Error("no Contabo instance has the address the box beat from");
  const verb = String(inst.status).toLowerCase() === "stopped" ? "start" : "restart";
  await contabo(fetchFn, token, "POST", `/v1/compute/instances/${inst.instanceId}/actions/${verb}`);
  return { instanceId: inst.instanceId, status: inst.status, verb };
}

// ---------------------------------------------------------------- state (one Durable Object)
export class Rescue {
  constructor(ctx, env) { this.ctx = ctx; this.env = env; }

  async load() { return (await this.ctx.storage.get("s")) || {}; }
  async save(s) { await this.ctx.storage.put("s", s); }

  async fetch(req) {
    const url = new URL(req.url);
    if (url.pathname === "/beat" && req.method === "POST") return this.beat(req);
    if (url.pathname === "/status") return this.status();
    if (url.pathname === "/tick") { await this.tick(); return this.status(); }
    return new Response("not found", { status: 404 });
  }

  async beat(req) {
    const auth = req.headers.get("authorization") || "";
    const tok = auth.startsWith("Bearer ") ? auth.slice(7).trim() : "";
    if (tok.length < 32) return new Response("token required", { status: 401 });
    const s = await this.load();
    const h = await sha256hex(tok);
    if (!s.token_hash) s.token_hash = h;                 // first beat claims the rescuer
    else if (s.token_hash !== h) return new Response("wrong token", { status: 403 });
    let body = {};
    try { body = await req.json(); } catch { /* a beat with no body still counts */ }
    s.last_beat_ms = Date.now();
    s.box_ip = req.headers.get("cf-connecting-ip") || s.box_ip;
    s.box = { verdict: String(body.verdict || ""), reasons: (body.reasons || []).slice(0, 12).map(String),
              uptime_min: body.uptime_min ?? null, terminals: body.terminals ?? null, desktop: body.desktop ?? null,
              commit_free_pct: body.commit_free_pct ?? null, disk_free_gb: body.disk_free_gb ?? null, host: String(body.host || "") };
    if (s.in_a_row) { s.history = [...(s.history || []), { at: new Date().toISOString(), event: "BACK", after_restarts: s.in_a_row }].slice(-20); }
    s.in_a_row = 0;
    await this.save(s);
    return Response.json({ ok: true });
  }

  async tick() {
    const s = await this.load();
    const now = Date.now();
    const d = decide(s, now, this.env);
    const ns = { ...d.state, last_tick: new Date(now).toISOString(), last_why: d.why };
    if (d.action === "restart") {
      try {
        const r = await rescueBox(this.env, ns.box_ip);
        ns.restarts = [...ns.restarts, now];
        ns.in_a_row = (ns.in_a_row || 0) + 1;
        ns.history = [...(ns.history || []), { at: new Date(now).toISOString(), event: r.verb.toUpperCase(), why: d.why, status_before: r.status }].slice(-20);
        ns.last_why = `${r.verb} sent (${d.why})`;
      } catch (e) {
        ns.last_error = `${new Date(now).toISOString()} ${e.message}`;
        ns.last_why = `RESCUE FAILED: ${e.message}`;
      }
    }
    await this.save(ns);
  }

  async status() {
    const s = await this.load();
    const age = s.last_beat_ms ? Math.round((Date.now() - s.last_beat_ms) / MIN) : null;
    return Response.json({
      armed: !!s.token_hash, last_beat_at: s.last_beat_ms ? new Date(s.last_beat_ms).toISOString() : null,
      beat_age_min: age, box: s.box || null, state: s.last_why || null, last_tick: s.last_tick || null,
      restarts_24h: (s.restarts || []).filter((t) => Date.now() - t < 24 * 60 * MIN).length,
      in_a_row: s.in_a_row || 0, last_error: s.last_error || null, history: s.history || [],
      paused: this.env.PAUSED === "1",
    });
  }
}

function stub(env) { return env.RESCUE.get(env.RESCUE.idFromName("box")); }

export default {
  async fetch(req, env) {
    const p = new URL(req.url).pathname;
    if (p === "/beat" || p === "/status") return stub(env).fetch(req);
    return new Response("quant-box-rescue: POST /beat, GET /status\n");
  },
  async scheduled(_event, env, ctx) {
    ctx.waitUntil(stub(env).fetch("https://rescue/tick"));
  },
};
