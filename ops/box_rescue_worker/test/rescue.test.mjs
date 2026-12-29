import { test } from "node:test";
import assert from "node:assert/strict";
import { decide, rescueBox, Rescue, ipOf } from "../src/index.js";

const MIN = 60_000, T0 = Date.parse("2026-12-29T16:00:00Z");
const env = { SILENT_MIN: "30", GAP_MIN: "45", MAX_PER_DAY: "3", MAX_IN_A_ROW: "3", PAUSED: "0" };

test("not armed before the first beat", () => assert.match(decide({}, T0, env).why, /NOT_ARMED/));
test("fresh beat -> nothing", () => assert.equal(decide({ last_beat_ms: T0 - 10 * MIN }, T0, env).action, "none"));
test("silent -> restart", () => assert.equal(decide({ last_beat_ms: T0 - 31 * MIN }, T0, env).action, "restart"));
test("paused -> nothing", () => assert.match(decide({ last_beat_ms: T0 - 99 * MIN }, T0, { ...env, PAUSED: "1" }).why, /PAUSED/));
test("gap after a restart", () => {
  const d = decide({ last_beat_ms: T0 - 99 * MIN, restarts: [T0 - 20 * MIN], in_a_row: 1 }, T0, env);
  assert.equal(d.action, "none"); assert.match(d.why, /waiting/);
  assert.equal(decide({ last_beat_ms: T0 - 99 * MIN, restarts: [T0 - 50 * MIN], in_a_row: 1 }, T0, env).action, "restart");
});
test("gives up after 3 in a row", () => assert.match(decide({ last_beat_ms: T0 - 999 * MIN, restarts: [T0 - 300 * MIN], in_a_row: 3 }, T0, env).why, /GAVE_UP/));
test("daily budget", () => {
  const r = [T0 - 600 * MIN, T0 - 400 * MIN, T0 - 200 * MIN];
  assert.match(decide({ last_beat_ms: T0 - 999 * MIN, restarts: r, in_a_row: 1 }, T0, env).why, /budget/);
  assert.equal(decide({ last_beat_ms: T0 - 999 * MIN, restarts: [T0 - 25 * 60 * MIN], in_a_row: 1 }, T0, env).action, "restart");
});
test("ipOf covers v4, v6 and additional", () => {
  assert.deepEqual(ipOf({ ipConfig: { v4: { ip: "1.2.3.4" }, v6: { ip: "2A02::1" } }, additionalIps: [{ v4: { ip: "5.6.7.8" } }] }),
    ["1.2.3.4", "2a02::1", "5.6.7.8"]);
});

function fakeFetch(instances, calls) {
  return async (url, init = {}) => {
    calls.push(`${init.method || "GET"} ${url}`);
    if (url.includes("openid-connect/token")) return new Response(JSON.stringify({ access_token: "t" }));
    if (url.includes("/v1/compute/instances?")) return new Response(JSON.stringify({ data: instances }));
    if (url.includes("/actions/")) { assert.match(init.headers["x-request-id"], /^[0-9a-f-]{36}$/); return new Response("{}"); }
    return new Response("no", { status: 500 });
  };
}
const secrets = { CONTABO_CLIENT_ID: "a", CONTABO_CLIENT_SECRET: "b", CONTABO_API_USER: "c", CONTABO_API_PASSWORD: "d" };

test("rescue restarts the matching running instance", async () => {
  const calls = [];
  const r = await rescueBox(secrets, "9.9.9.9", fakeFetch([{ instanceId: 1, status: "running", ipConfig: { v4: { ip: "1.1.1.1" } } },
    { instanceId: 2, status: "running", ipConfig: { v4: { ip: "9.9.9.9" } } }], calls));
  assert.equal(r.instanceId, 2); assert.equal(r.verb, "restart");
  assert.ok(calls.includes("POST https://api.contabo.com/v1/compute/instances/2/actions/restart"));
});
test("rescue starts a stopped instance", async () => {
  const r = await rescueBox(secrets, "9.9.9.9", fakeFetch([{ instanceId: 2, status: "stopped", ipConfig: { v4: { ip: "9.9.9.9" } } }], []));
  assert.equal(r.verb, "start");
});
test("rescue refuses with no match or missing secret", async () => {
  await assert.rejects(rescueBox(secrets, "8.8.8.8", fakeFetch([{ instanceId: 2, ipConfig: { v4: { ip: "9.9.9.9" } } }], [])), /no Contabo instance/);
  await assert.rejects(rescueBox({}, "9.9.9.9", fakeFetch([], [])), /secret/);
});

function memStorage() { const m = new Map(); return { get: async (k) => structuredClone(m.get(k)), put: async (k, v) => { m.set(k, structuredClone(v)); } }; }
const beat = (tok, ip = "9.9.9.9") => new Request("https://x/beat", { method: "POST",
  headers: { authorization: `Bearer ${tok}`, "cf-connecting-ip": ip }, body: JSON.stringify({ verdict: "OK", reasons: [] }) });

test("first beat claims the token, another token is refused, status has no secret", async () => {
  const o = new Rescue({ storage: memStorage() }, env);
  const good = "a".repeat(64);
  assert.equal((await o.fetch(beat("short"))).status, 401);
  assert.equal((await o.fetch(beat(good))).status, 200);
  assert.equal((await o.fetch(beat("b".repeat(64)))).status, 403);
  assert.equal((await o.fetch(beat(good))).status, 200);
  const st = await (await o.fetch(new Request("https://x/status"))).text();
  assert.ok(!st.includes(good) && !st.includes("9.9.9.9") && !st.includes("token_hash"));
  assert.equal(JSON.parse(st).armed, true);
});
