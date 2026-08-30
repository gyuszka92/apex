#!/usr/bin/env python3
"""APEX runtime: lap state, telemetry, ledger, flags. Stdlib only.

Global state:  ~/.claude/apex/  (config.json, telemetry/, CHANGELOG.md)
Project state: ./.apex/         (laps/<id>/, knowledge/, current-lap.json)
All telemetry aggregates globally; lap artifacts stay in the project.
"""
import argparse
import json
import re
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

GLOBAL_DIR = Path.home() / ".claude" / "apex"
TELEMETRY_DIR = GLOBAL_DIR / "telemetry"
CONFIG_PATH = GLOBAL_DIR / "config.json"
LAPS_LOG = TELEMETRY_DIR / "laps.jsonl"
LEDGER_LOG = TELEMETRY_DIR / "ledger.jsonl"
FLAGS_PATH = TELEMETRY_DIR / "flags.md"
PROJECT_DIR = Path.cwd() / ".apex"
POINTER_PATH = PROJECT_DIR / "current-lap.json"

DEFAULT_CONFIG = {
    "minimax_key": "",
    "minimax_base_url": "https://api.minimax.io/anthropic",
    "minimax_model": "MiniMax-M3[1m]",
    "fable_audit_threshold": 60,
    "fable_check_threshold": 60,
    "digest_max_lines": 15,
    "weekly_fable_allocation": 0,
}


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_json(path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def append_jsonl(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def config():
    cfg = dict(DEFAULT_CONFIG)
    cfg.update(load_json(CONFIG_PATH, {}))
    return cfg


def project_name():
    return Path.cwd().name


def git_head():
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip() if out.returncode == 0 else None
    except OSError:
        return None


def current_lap():
    ptr = load_json(POINTER_PATH, None)
    if not ptr:
        return None, None
    lap_path = PROJECT_DIR / "laps" / ptr["id"] / "lap.json"
    return load_json(lap_path, None), lap_path


def slugify(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug[:40] or "lap"


def active_minutes(lap, ended, cap=30):
    # Active time, not wall clock: gaps between checkpoints are capped so an
    # overnight or multi-day pause doesn't make lap cards incomparable.
    times = sorted(datetime.fromisoformat(t)
                   for t in [lap["started"], *lap["stages"].values(), ended])
    total = sum(min((b - a).total_seconds() / 60, cap)
                for a, b in zip(times, times[1:]))
    return round(total, 1)


def cmd_lap_start(args):
    laps_dir = PROJECT_DIR / "laps"
    laps_dir.mkdir(parents=True, exist_ok=True)
    (PROJECT_DIR / "knowledge").mkdir(parents=True, exist_ok=True)
    existing, _ = current_lap()
    if existing:
        sys.exit(f"ERROR: lap {existing['id']} is still active. Finish it (lap-end) or abandon it first.")
    nums = [int(p.name.split("-")[0]) for p in laps_dir.iterdir() if p.is_dir() and p.name[:3].isdigit()]
    lap_id = f"{max(nums, default=0) + 1:03d}-{slugify(args.title)}"
    lap = {
        "id": lap_id,
        "title": args.title,
        "route": args.route,
        "risk": args.risk,
        "presence": args.presence,
        "project": project_name(),
        "started": now_iso(),
        "git_base": git_head(),
        "stages": {},
        "reworks": 0,
    }
    save_json(laps_dir / lap_id / "lap.json", lap)
    save_json(POINTER_PATH, {"id": lap_id})
    print(json.dumps({"ok": True, "lap": lap, "lap_dir": str(laps_dir / lap_id)}))


def cmd_stage(args):
    lap, lap_path = current_lap()
    if not lap:
        sys.exit("ERROR: no active lap. Run lap-start first (/apex:frame).")
    lap["stages"][args.name] = now_iso()
    save_json(lap_path, lap)
    print(json.dumps({"ok": True, "id": lap["id"], "stages_done": list(lap["stages"])}))


def cmd_rework(args):
    lap, lap_path = current_lap()
    if not lap:
        sys.exit("ERROR: no active lap.")
    lap["reworks"] += 1
    save_json(lap_path, lap)
    print(json.dumps({"ok": True, "reworks": lap["reworks"]}))


def cmd_lap_end(args):
    lap, lap_path = current_lap()
    if not lap:
        sys.exit("ERROR: no active lap.")
    ended = now_iso()
    fable_calls = [r for r in read_jsonl(LEDGER_LOG)
                   if r.get("project") == lap["project"] and r.get("lap") == lap["id"]]
    record = {
        "ts": ended,
        "project": lap["project"],
        "id": lap["id"],
        "title": lap["title"],
        "route": lap["route"],
        "risk": lap["risk"],
        "presence": lap.get("presence", "local"),
        "minutes": active_minutes(lap, ended),
        "stages": list(lap["stages"]),
        "reworks": lap["reworks"],
        "fable_calls": len(fable_calls),
        "outcome": args.outcome,
    }
    append_jsonl(LAPS_LOG, record)
    lap["ended"] = ended
    lap["outcome"] = args.outcome
    save_json(lap_path, lap)
    POINTER_PATH.unlink()
    history = [r for r in read_jsonl(LAPS_LOG)
               if r["route"] == lap["route"] and r["outcome"] == "shipped" and r["id"] != lap["id"]][-10:]
    card = {"ok": True, "lap": record, "route_history": None, "personal_best": False}
    if history:
        mins = [r["minutes"] for r in history]
        card["route_history"] = {
            "laps": len(history),
            "median_minutes": round(statistics.median(mins), 1),
            "best_minutes": min(mins),
            "rework_rate": round(sum(r["reworks"] for r in history) / len(history), 2),
        }
        card["personal_best"] = args.outcome == "shipped" and record["minutes"] < min(mins)
    print(json.dumps(card))


def cmd_flag(args):
    lap, _ = current_lap()
    ctx = f"{project_name()}/{lap['id']}" if lap else project_name()
    stage = max(lap["stages"], key=lap["stages"].get) if lap and lap["stages"] else "-"
    FLAGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with FLAGS_PATH.open("a", encoding="utf-8") as f:
        f.write(f"- {now_iso()} [{ctx} @{stage}] {args.text}\n")
    print(json.dumps({"ok": True, "flagged": args.text}))


def cmd_fable(args):
    lap, _ = current_lap()
    record = {
        "ts": now_iso(),
        "project": project_name(),
        "lap": lap["id"] if lap else None,
        "job": args.job,
        "outcome": args.outcome,
        "note": args.note or "",
    }
    append_jsonl(LEDGER_LOG, record)
    week = [r for r in read_jsonl(LEDGER_LOG) if (datetime.now(timezone.utc) - datetime.fromisoformat(r["ts"])).days < 7]
    print(json.dumps({"ok": True, "fable_calls_last_7d": len(week)}))


def cmd_telemetry(args):
    laps = read_jsonl(LAPS_LOG)
    ledger = read_jsonl(LEDGER_LOG)
    if not laps and not ledger:
        print("No telemetry yet. Drive some laps.")
        return
    print("# APEX telemetry\n")
    routes = sorted({r["route"] for r in laps})
    if routes:
        print("| Route | Laps | Median min | Best min | Rework rate | Fable calls |")
        print("|---|---|---|---|---|---|")
        for route in routes:
            rs = [r for r in laps if r["route"] == route]
            mins = [r["minutes"] for r in rs]
            print(f"| {route} | {len(rs)} | {statistics.median(mins):.0f} | {min(mins):.0f} "
                  f"| {sum(r['reworks'] for r in rs) / len(rs):.2f} | {sum(r['fable_calls'] for r in rs)} |")
    if ledger:
        outcomes = {}
        for r in ledger:
            outcomes[r["outcome"]] = outcomes.get(r["outcome"], 0) + 1
        total = len(ledger)
        print(f"\n**Fable ledger:** {total} calls - " +
              ", ".join(f"{k}: {v} ({v * 100 // total}%)" for k, v in sorted(outcomes.items())))
        by_job = {}
        for r in ledger:
            by_job.setdefault(r["job"], []).append(r["outcome"])
        print("\n| Fable job | Calls | Decisive | Confirming | Wasted |")
        print("|---|---|---|---|---|")
        for job, outs in sorted(by_job.items()):
            print(f"| {job} | {len(outs)} | {outs.count('decisive')} | {outs.count('confirming')} | {outs.count('wasted')} |")
    flags = FLAGS_PATH.read_text(encoding="utf-8").strip().splitlines() if FLAGS_PATH.exists() else []
    print(f"\n**Unprocessed flags:** {len(flags)}" + (" — run /apex:pitstop" if len(flags) >= 5 else ""))


def cmd_status(args):
    lap, _ = current_lap()
    cfg = config()
    flags = FLAGS_PATH.read_text(encoding="utf-8").strip().splitlines() if FLAGS_PATH.exists() else []
    # Presence is about where Gyula is, not which project he's in — carry the last lap's answer
    # forward globally as the default so frame only ever needs a confirmation tap.
    prior = [r.get("presence") for r in read_jsonl(LAPS_LOG) if r.get("presence")]
    print(json.dumps({
        "active_lap": lap,
        "last_presence": prior[-1] if prior else "local",
        "unprocessed_flags": len(flags),
        "m3_configured": bool(cfg["minimax_key"]),
        "config": {k: v for k, v in cfg.items() if k != "minimax_key"},
    }))


def cmd_config(args):
    cfg = load_json(CONFIG_PATH, {})
    if args.set:
        key, _, value = args.set.partition("=")
        cfg[key] = int(value) if value.isdigit() else value
        save_json(CONFIG_PATH, cfg)
        print(json.dumps({"ok": True, key: cfg[key]}))
    elif args.get:
        print(json.dumps(config().get(args.get)))
    else:
        print(json.dumps(config(), indent=2))


def main():
    parser = argparse.ArgumentParser(prog="apex")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("lap-start")
    p.add_argument("--title", required=True)
    p.add_argument("--route", required=True)
    p.add_argument("--risk", type=int, required=True)
    p.add_argument("--presence", choices=["local", "remote"], default="local")
    p.set_defaults(fn=cmd_lap_start)

    p = sub.add_parser("stage")
    p.add_argument("--name", required=True)
    p.set_defaults(fn=cmd_stage)

    p = sub.add_parser("rework")
    p.set_defaults(fn=cmd_rework)

    p = sub.add_parser("lap-end")
    p.add_argument("--outcome", choices=["shipped", "abandoned"], required=True)
    p.set_defaults(fn=cmd_lap_end)

    p = sub.add_parser("flag")
    p.add_argument("--text", required=True)
    p.set_defaults(fn=cmd_flag)

    p = sub.add_parser("fable")
    p.add_argument("--job", required=True, choices=["plan-audit", "check", "debug", "pitstop", "other"])
    p.add_argument("--outcome", required=True, choices=["decisive", "confirming", "wasted"])
    p.add_argument("--note")
    p.set_defaults(fn=cmd_fable)

    p = sub.add_parser("telemetry")
    p.set_defaults(fn=cmd_telemetry)

    p = sub.add_parser("status")
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("config")
    p.add_argument("--set", metavar="KEY=VALUE")
    p.add_argument("--get", metavar="KEY")
    p.set_defaults(fn=cmd_config)

    args = parser.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
