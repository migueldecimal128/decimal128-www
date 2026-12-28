#!/bin/bash
# SPDX-FileCopyrightText: 2026 MiguelDecimal128
# SPDX-License-Identifier: MIT

# =============================================================================
#  splice_benchmark_reports.sh  —  STAGE B: regenerate reports from the store.
# =============================================================================
#  Reads ONLY the JSONL store (results.*.jsonl / runs.*.jsonl) and rewrites the
#  generated tables inside the www report pages, in place, leaving hand-written
#  prose untouched. Then verifies every generated block matches the store.
#
#  This stage NEVER runs a benchmark and NEVER invokes an emit_<lang>.py.
#  Producing new numbers is the SEPARATE store-only stage
#  (./update_benchmark_stores.sh). Crossing this boundary is a defect.
#  See ArchSplitStoreWorkOrder.md.
#
#  Pages handled:
#    ../benchmark-*.md              (gen_bench.py)             — the per-port + compare reports
#
#  Pages under ../reviews/ are NEVER spliced here: review editions (e.g.
#  ../reviews/dotnet/net11-preview7.md) are point-in-time snapshots of the
#  store as it stood when the review was written. To refresh one deliberately,
#  run its generator by hand (gen_bench_net11_preview7.py --splice).
#
#  This edits working-tree .md files only. Committing/publishing is a separate,
#  explicit human step.
# =============================================================================
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

echo "===== splice: benchmark-*.md (gen_bench.py) ====="
for f in ../benchmark-*.md; do
  if grep -q 'BEGIN GENERATED' "$f"; then
    echo "  splicing $f"
    python3 gen_bench.py --splice "$f"
  fi
done

echo "===== verify (every block must be [OK]; any [DIFF] fails) ====="
diffs=0
for f in ../benchmark-*.md; do
  if grep -q 'BEGIN GENERATED' "$f"; then
    out="$(python3 gen_bench.py --check "$f" 2>&1)"
    echo "$out" | grep '\[DIFF\]' && diffs=1
  fi
done

if [ "$diffs" -eq 0 ]; then
  echo "all generated blocks in sync with the store [OK]"
else
  echo "!! DIFF remained after splice — investigate"; exit 1
fi
echo
echo ">>> Report pages regenerated. Review 'git status'/'git diff', then commit if desired."
