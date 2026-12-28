#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 MiguelDecimal128
# SPDX-License-Identifier: MIT

"""Phase 3 — swift emit. Build + run decimal128-swift Decimal128Swept 4×
(SWEPT_PROFILE, SWEPT_JSONL=1), collect the store-shaped JSON lines, and REWRITE
results.swift.jsonl (d128 + Foundation.Decimal peer where representable).
Mints run Rswsw2.

Usage: emit_swift.py [--pkg ~/decimal128/swift] [--run-id Rswsw2]
"""
# CONTRACT (store-only stage): this emitter writes ONLY the JSONL store
# (results.*.jsonl / runs.*.jsonl). It never writes a report page (*.md) and
# never imports or invokes gen_bench. Splicing reports is a separate stage
# (splice_benchmark_reports.sh / gen_bench.py). See ArchSplitStoreWorkOrder.md.
import json, os, sys, subprocess, collections

HERE = os.path.dirname(os.path.abspath(__file__))

import platform


def _host_arch():
    m = platform.machine().lower()
    return {"amd64": "x86_64", "x64": "x86_64", "x86_64": "x86_64",
            "aarch64": "arm64", "arm64": "arm64"}.get(m, m)


ARCH = _host_arch()
MACHINE = (f"Intel Core i9-9880H ({os.cpu_count()} cpus), x86_64"
           if ARCH == "x86_64" else "Apple M3 Pro (12 cores), arm64")


def _merge_store(path, recs, KEY):
    """Fold this run's recs into the on-disk store, upsert by KEY so other-arch
    and unmeasured rows survive (no clobber). Returns the merged dict."""
    store = {}
    if os.path.exists(path):
        for _l in open(path):
            _l = _l.strip()
            if _l:
                _e = json.loads(_l)
                store[KEY(_e)] = _e
    store.update(recs)
    return store
PROFILES = ["P-gen", "P-fin", "P-max", "FMA"]

def _git_head(path):
    """Short HEAD of the benchmarked port repo, '+dirty' if TRACKED files differ.

    A run record that names only the arm cannot tell two engine states apart;
    the commit is what makes a number reproducible. Untracked files are ignored
    (-uno) on purpose: build trees (build-bench/, bin/, obj/) live inside the port
    repos and would otherwise mark every run dirty. `git -C` resolves the enclosing
    repo, so any path inside the port works."""
    try:
        h = subprocess.run(["git", "-C", path, "rev-parse", "--short", "HEAD"],
                           capture_output=True, text=True, timeout=60)
        if h.returncode != 0:
            return "unknown"
        s = subprocess.run(["git", "-C", path, "status", "--porcelain", "-uno"],
                           capture_output=True, text=True, timeout=60)
        return h.stdout.strip() + ("+dirty" if (s.stdout or "").strip() else "")
    except Exception:
        return "unknown"


def _os_desc():
    rel = platform.mac_ver()[0]
    return f"macOS {rel} [Darwin {platform.release()}]" if rel else platform.platform()


def _tool_version(cmd, cwd=None):
    """First line of a toolchain version probe (e.g. `go version`).

    Provenance only: returns "unknown" rather than failing the run if the probe
    errors. Pinning the exact build matters because a compiler or runtime bump
    can move a number severalfold with no source change (a .NET preview bump
    once moved a peer's divide 4x while the port held flat) — a run record that
    names only the major version cannot tell those pictures apart.
    """
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=cwd)
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        return out.splitlines()[0].strip() if r.returncode == 0 and out else "unknown"
    except Exception:
        return "unknown"


def main():
    pkg = os.path.expanduser("~/decimal128/swift")
    run = "Rswsw2"
    a = sys.argv[1:]
    for i, x in enumerate(a):
        if x == "--pkg": pkg = os.path.expanduser(a[i+1])
        if x == "--run-id": run = a[i+1]

    subprocess.run(["swift", "build", "-c", "release", "--product", "Decimal128Swept"],
                   cwd=pkg, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    binary = os.path.join(pkg, ".build/release/Decimal128Swept")

    recs = {}
    KEY = lambda r: (r["lang"], r["impl"], r["op"], r["cat"], r["profile"], r["mode"], r["arch"])
    for prof in PROFILES:
        env = dict(os.environ, SWEPT_PROFILE=prof, SWEPT_JSONL="1", SWEPT_RUN=run)
        print(f"running swift swept SWEPT_PROFILE={prof} ...", flush=True)
        out = subprocess.run([binary], env=env, cwd=pkg, text=True, capture_output=True).stdout
        n = 0
        for line in out.splitlines():
            line = line.strip()
            if line.startswith("{"):
                r = json.loads(line); r["arch"] = ARCH; recs[KEY(r)] = r; n += 1
        print(f"   {n} rows")
    print(f"collected {len(recs)} swift records")

    KO = ["lang","impl","op","cat","profile","arch","mode","ns","run"]
    opo = {"add":0,"sub":1,"mul":2,"div":3,"fma":4}
    cato = {c:i for i,c in enumerate(["SQss","SQos","NQss","NQos","MQss","MQos","OQss","OQos","FQss","FQos","CP","WP","XP","CD","WD","XD","ET","PT","FN","FF","MIX"])}
    pro = {"P-fin":0,"P-gen":1,"P-max":2,"FMA":3}
    merged = _merge_store(os.path.join(HERE, f"results.swift.{ARCH}.jsonl"), recs, KEY)
    rows = sorted(merged.values(), key=lambda r:(r["impl"],opo[r["op"]],pro[r["profile"]],cato[r["cat"]]))
    with open(os.path.join(HERE, f"results.swift.{ARCH}.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps({k:r[k] for k in KO}, ensure_ascii=False) + "\n")
    print(f"rewrote results.swift.{ARCH}.jsonl ({len(rows)} records)")

    p = os.path.join(HERE, f"runs.{ARCH}.jsonl")
    runs = [json.loads(l) for l in open(p).read().splitlines() if l.strip()]
    runs = [r for r in runs if r["run"] != run]
    toolchain = f"{_os_desc()}; {_tool_version(['swift', '--version'])}."
    runs.append({"run": run, "date": "", "machine": MACHINE,
                 "port_commit": _git_head(pkg),
                 "os_toolchain": toolchain,
                 "engine": "Sources/Decimal128Swept (ContinuousClock, ~30ms/measurement min-over-reps, "
                           "opaque() black-box; _tte + - * / operators); SWEPT_JSONL emit",
                 "alternatives": "Foundation.Decimal (38-digit NSDecimal idiom peer, swept where representable)",
                 "ports": "decimal128-swift", "notes": "Phase-3 swift emit (emit_swift.py); P-gen/P-fin/P-max/FMA. Swift carries the opaque() tax. Add/sub bands sign-split ss/os as of 2026-07-28 (AddSubSignSplitWorkOrder; corpus regen by swift CorpusGen) — prior blended add/sub rows non-comparable."})
    with open(p, "w") as f:
        for r in runs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"upserted run '{run}'")
    by = collections.Counter((r["impl"],r["profile"]) for r in recs.values())
    for k in sorted(by): print(f"   {k}: {by[k]}")

if __name__ == "__main__":
    main()
