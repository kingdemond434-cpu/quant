"""Runner twin detector (Audit 12-01 22:06Z condition 2).

Every sha the runner RAN, and every verdict file on GitHub claude/final-r25 runner_verdicts/, must have a
byte-identical twin in /mnt/project-files/box_inbox/runner_verdicts/<sha>.json (written by Audit).
Usage: python3 check_runner_twins.py <runner.jsonl mirror copied from claude_jobs\\outbox>
Exit 0 clean; 1 on any orphan (then: create claude_jobs\\RUNNER_HOLD on the box and alarm Audit).
"""
import json, subprocess, sys
from pathlib import Path

TWINS = Path("/mnt/project-files/box_inbox/runner_verdicts")
REPO, REF = "kingdemond434-cpu/quant", "claude/final-r25"


def gh(path: str) -> bytes:
    return subprocess.run(["gh", "api", path, "-H", "Accept: application/vnd.github.raw"], check=True, capture_output=True).stdout


def main() -> int:
    bad = []
    ran = set()
    if len(sys.argv) > 1:
        for ln in Path(sys.argv[1]).read_text("utf-8-sig").splitlines():
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if r.get("ev") == "RUN":
                ran.add(str(r.get("sha256", "")).lower())
    for sha in sorted(ran):
        if not (TWINS / f"{sha}.json").is_file():
            bad.append(f"RUN {sha} has no Audit twin")
    listing = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/contents/runner_verdicts?ref={REF}"], check=True, capture_output=True).stdout)
    for f in listing:
        name = f["name"]
        twin = TWINS / name
        if not twin.is_file():
            bad.append(f"GitHub {name} has no Audit twin")
        elif gh(f"repos/{REPO}/contents/runner_verdicts/{name}?ref={REF}") != twin.read_bytes():
            bad.append(f"GitHub {name} differs from its Audit twin")
    for b in bad:
        print("ORPHAN:", b)
    print(f"runner twins: {len(ran)} run sha(s), {len(listing)} GitHub verdict(s), {len(bad)} orphan(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
