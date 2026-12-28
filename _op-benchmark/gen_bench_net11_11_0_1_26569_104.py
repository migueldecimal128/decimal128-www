#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 MiguelDecimal128
# SPDX-License-Identifier: MIT
"""Benchmark tables for the .NET 11.0.1 review edition
(SDK 11.0.101, runtime 11.0.1, build servicing.26569.104).

DELIBERATELY STANDALONE, like the earlier gen_bench_net11_*.py: it does not import
gen_bench.py, so later changes to the shared generator cannot break an archived review.

Data:
  * Decimal128 (.NET 11) and decimal128-csharp-bid: the five-round stability snapshot in
    stability/net11-11.0.1/<machine>/round<N>.results.jsonl. Every cell shown is the
    MEDIAN of its five rounds. The snapshot is kept out of the shared results.*.jsonl store
    on purpose: that store is keyed without the run id, so five rounds would collapse to
    whichever was upserted last.
    Rounds were produced by emit_csharp_bid.py (the copy that ran is
    stability/net11-11.0.1/emit_csharp_bid.used.py; it differs from the store copy only in
    recording the host CPU's own name) driving SweptBench.cs, one process per cell.
    decimal128-csharp-bid 8b74efa (the M3 Pro's runs record 3faab15, a test-only commit on
    top of 8b74efa: src/ and benchmark/ are identical).
  * libbid C: the standing C arm in the shared store (lang c; arm64 run Rc2, x86_64 run
    xRc2), runtime-independent.

Spread of a cell = (max - min) / median over its rounds. Only spreads and ratios are
compared across machines, never absolute times.

Usage (run from this directory):
    gen_bench_net11_11_0_1_26569_104.py --emit  <id>        print one block to stdout
    gen_bench_net11_11_0_1_26569_104.py --splice [FILE]     splice all blocks into FILE
    gen_bench_net11_11_0_1_26569_104.py --check  [FILE]     diff each block vs FILE
FILE defaults to the review page (../reviews/dotnet/net11-11.0.1-26569.104.md).
"""
import json, glob, math, os, re, statistics, sys

HERE   = os.path.dirname(os.path.abspath(__file__))
DATA   = os.path.join(HERE, "stability", "net11-11.0.1")
TARGET = os.path.normpath(os.path.join(HERE, "..", "reviews", "dotnet", "net11-11.0.1-26569.104.md"))

SUT, PORT, LIB = "System.Numerics.Decimal128", "d128", "libbid"

# (directory, label, arch in the shared store or None, marker suffix or None).
MACHINES = [("arm64-m3pro", "Apple M3 Pro, macOS (arm64)",         "arm64",  ""),
            ("x86_64-i9",   "Intel Core i9-9880H, macOS (x86-64)", "x86_64", "-x86"),
            ("x86_64-i7",   "Intel Core i7-8650U, Linux (x86-64)", None,     None)]

TABLES = {
  "net11-pfin-abs": ("P-fin", [("add","MIX"),("sub","MIX"),("mul","CP"),("mul","WP"),
                               ("div","CD"),("div","WD"),("div","ET"),("div","PT")]),
  "net11-add-abs":  ("P-gen", [("add", c) for c in ("SQss","SQos","NQss","NQos","MQss","MQos","OQss","OQos","FQss","FQos")]),
  "net11-sub-abs":  ("P-gen", [("sub", c) for c in ("SQss","SQos","NQss","NQos","MQss","MQos","OQss","OQos","FQss","FQos")]),
  "net11-mul-abs":  ("P-gen", [("mul", c) for c in ("CP","WP","XP")]),
  "net11-div-abs":  ("P-gen", [("div", c) for c in ("CD","WD","XD","ET","PT")]),
  "net11-pmax-abs": ("P-max", [(op, c) for op in ("add","sub") for c in ("SQss","SQos","OQss","OQos","FQss","FQos")]
                              + [("mul","XP"),("div","XD")]),
  "net11-fma-abs":  ("FMA",   [("fma","FN"),("fma","FF")]),
}
# Every measured cell, in page order (stability tables).
ROWS = [(profile, op, cat) for profile, pairs in TABLES.values() for op, cat in pairs]

def load_rounds(machine):
    """[{(profile, op, cat): {impl: ns}}, ...] one dict per round, in round order."""
    files = sorted(glob.glob(os.path.join(DATA, machine, "round*.results.jsonl")),
                   key=lambda p: int(re.search(r"round(\d+)", p).group(1)))
    rounds = []
    for f in files:
        d = {}
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                d.setdefault((r["profile"], r["op"], r["cat"]), {})[r["impl"]] = r["ns"]
        rounds.append(d)
    for d in rounds:
        if set(d) != set(ROWS) or any(set(v) != {SUT, PORT} for v in d.values()):
            raise SystemExit(f"{machine}: a round does not cover every cell and both arms")
    return rounds

def load_libbid():
    idx = {}
    for path in glob.glob(os.path.join(HERE, "results.c.*.jsonl")):
        for line in open(path):
            if line.strip():
                r = json.loads(line)
                if r["impl"] == LIB:
                    idx[(r["arch"], r["profile"], r["op"], r["cat"])] = r["ns"]
    return idx

def spread(xs):
    return (max(xs) - min(xs)) / statistics.median(xs)

def geomean(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))

def p90(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, math.ceil(0.9 * len(xs)) - 1)]

def pct(x):
    return f"{100 * x:.1f}%"

def abs_block(rounds, lib, arch, profile, pairs):
    out = ["| op | cat | Decimal128 (.NET 11) | libbid C | decimal128-csharp-bid |",
           "|---|---|---:|---:|---:|"]
    for op, cat in pairs:
        k = (profile, op, cat)
        sut = statistics.median(d[k][SUT] for d in rounds)
        port = statistics.median(d[k][PORT] for d in rounds)
        lb = lib.get((arch, profile, op, cat))
        out.append(f"| {op} | {cat} | {sut:.2f} | {f'{lb:.2f}' if lb is not None else '—'} | {port:.2f} |")
    return "\n".join(out)

def summary_block(data):
    out = ["| machine | rounds × cells | Decimal128 geomean, round to round | Decimal128 time ÷ port time (geomean), by round | per-cell spread, Decimal128: median / 90th pct / max | per-cell spread, port: median / 90th pct / max |",
           "|---|---:|---:|---|---|---|"]
    for machine, label, _a, _s in MACHINES:
        rounds = data[machine]
        g_sut = [geomean([d[k][SUT] for k in ROWS]) for d in rounds]
        ratio = [geomean([d[k][SUT] / d[k][PORT] for k in ROWS]) for d in rounds]
        s_sut = [spread([d[k][SUT] for d in rounds]) for k in ROWS]
        s_port = [spread([d[k][PORT] for d in rounds]) for k in ROWS]
        out.append(f"| {label} | {len(rounds)} × {len(ROWS)} | {pct(spread(g_sut))} | "
                   + ", ".join(f"{s:.2f}×" for s in ratio) + " | "
                   + " / ".join(pct(f(s_sut)) for f in (statistics.median, p90, max)) + " | "
                   + " / ".join(pct(f(s_port)) for f in (statistics.median, p90, max)) + " |")
    return "\n".join(out)

def cells_block(data):
    heads = [label.split(",")[0].replace("Apple ", "").replace("Intel Core ", "") for _m, label, _a, _s in MACHINES]
    out = ["| profile | op | cat | " + " | ".join(f"{h}: Decimal128 / port" for h in heads) + " |",
           "|---|---|---|" + "|".join(["---:"] * len(heads)) + "|"]
    for k in ROWS:
        cells = [f"{pct(spread([d[k][SUT] for d in data[m]]))} / {pct(spread([d[k][PORT] for d in data[m]]))}"
                 for m, _l, _a, _s in MACHINES]
        out.append(f"| {k[0]} | {k[1]} | {k[2]} | " + " | ".join(cells) + " |")
    return "\n".join(out)

def all_blocks():
    data = {m: load_rounds(m) for m, _l, _a, _s in MACHINES}
    lib = load_libbid()
    blocks = {}
    for base, (profile, pairs) in TABLES.items():
        for machine, _label, arch, suffix in MACHINES:
            if arch is not None:
                blocks[base + suffix] = abs_block(data[machine], lib, arch, profile, pairs)
    blocks["net11-stability-summary"] = summary_block(data)
    blocks["net11-stability-cells"] = cells_block(data)
    return blocks

def marker_re(sid):
    b = re.escape(f"<!-- BEGIN GENERATED {sid} -->")
    e = re.escape(f"<!-- END GENERATED {sid} -->")
    return re.compile(b + r"\n(?:.*?\n)?" + e, re.DOTALL)

def current_block(text, sid):
    m = marker_re(sid).search(text)
    if not m:
        return None
    return m.group(0).split("\n", 1)[1].rsplit("\n", 1)[0].strip("\n")

def splice(text, sid, block):
    repl = f"<!-- BEGIN GENERATED {sid} -->\n\n{block}\n\n<!-- END GENERATED {sid} -->"
    new, n = marker_re(sid).subn(lambda _: repl, text)
    if n == 0:
        raise ValueError(f"no marker region for {sid}")
    return new

def main():
    blocks = all_blocks()
    args = sys.argv[1:]
    if not args:
        print(__doc__); return
    if args[0] == "--emit":
        print(blocks[args[1]]); return
    if args[0] in ("--splice", "--check"):
        path = args[1] if len(args) > 1 else TARGET
        text = open(path).read()
        ok = True
        missing = [sid for sid in blocks if not marker_re(sid).search(text)]
        if missing:
            sys.stderr.write(f"no marker region for: {', '.join(missing)}\n"); sys.exit(1)
        for sid, block in blocks.items():
            if args[0] == "--check":
                same = (current_block(text, sid) == block)
                print(f"[{'OK ' if same else 'DIFF'}] {sid}")
                ok = ok and same
            else:
                text = splice(text, sid, block)
        if args[0] == "--splice":
            open(path, "w").write(text)
            print(f"spliced -> {path}")
        else:
            sys.exit(0 if ok else 1)
        return
    sys.stderr.write(f"unknown arg {args[0]}\n"); sys.exit(2)

if __name__ == "__main__":
    main()
