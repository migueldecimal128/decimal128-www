---
layout: default
permalink: /whitepapers/points-of-departure.html
title: "Points of Departure: A Co-Author's Supplement to the Go Decimal Proposal"
description: "Where a co-author of the Go decimal proposal differs from it, point by point, with the proposal's position, the alternative, and the evidence for each."
heading: "Points of Departure (A Co-Author's Supplement to the Go Decimal Proposal)"
---

<div class="whitepaper" markdown="1">

*Working draft. Entries are added and revised as the proposal evolves; the revision history of this page is public.*

<div class="whitepaper-abstract" markdown="1">

**Abstract.** *To be written.*

</div>

---

## Summary

Entries are listed in order of priority. Identifiers are permanent: a new entry takes the next number and is placed by priority.

| ID | Topic | Status | Raised | Last revised |
|----|-------|--------|--------|--------------|
| [D-1](#d-1) | Computation in decimal128 only | open | 2026-12-11 | 2026-12-12 |
| [D-2](#d-2) | Operation names: IEEE 754 vs package math | open | 2026-12-11 | 2026-12-11 |
| [D-3](#d-3) | Canonical text form: General Decimal Arithmetic vs float64 `%g` | open | 2026-12-12 | 2026-12-22 |

---

<a id="d-1"></a>
## D-1. Computation in decimal128 only

**Status:** open · raised 2026-12-11 · last revised 2026-12-12

**Proposal position:** *To be written.*

**This paper's position:** support only decimal128 for arithmetic.

**Rationale:** *To be written.*

**Evidence:** application and microbenchmark measurements, filed with the proposal as issue #48 [4] (2026-11-23) in answer to its "Why not just decimal128?", whose performance point ends: "Workload measurements are needed to show whether it justifies supporting both widths." Full tables for both machines are in the benchmark's results [5].

*Method.* Five programs, Go translations of the UW-Madison DFP Benchmark suite v1.0 (euro conversion, risk management, tax preparation in three forms, banking) and Cowlishaw's telco, each the same source at both widths, reaching the library through one adapter. Each width reads the suite's own inputs in its own encoding (64-bit or 128-bit BID), and every run is gated against the suite's reference output. `decimal64` and one `decimal128` build come from one toolchain; the proposal's own `decimal128` build is a second column, so the conclusion does not depend on the co-author's implementation. Timing is each program's compute loop, fastest of 9 gated runs, all builds interleaved, on an Apple M3 Pro (arm64) and an Intel Core i9-9880H (amd64), 2026-11-23.

*Results, arm64, ns per record.* A percentage is `decimal64`'s time against that column's: + means `decimal64` is slower.

| Program | `decimal64` | `decimal128`, proposal's build | `decimal128`, co-author's build | vs proposal's | vs co-author's |
|---|--:|--:|--:|--:|--:|
| euro conversion | 877.1 | 888.3 | 863.1 | −1% | +2% |
| risk management | 5,510.4 | 5,787.5 | 5,704.2 | −5% | −3% |
| tax, federal | 2,724.1 | 2,352.7 | 2,204.7 | +16% | +24% |
| tax, California | 580.4 | 502.5 | 443.8 | +15% | +31% |
| tax, North Carolina | 926.3 | 804.1 | 708.0 | +15% | +31% |
| banking | 648.2 | 648.2 | 636.1 | 0% | +2% |
| telco | 35.5 | 32.1 | 28.8 | +11% | +23% |
| geometric mean | | | | **+7.0%** | **+14.7%** |

On amd64 the picture is the same: geometric means **+6.0%** and **+13.6%**; `decimal64` faster only on risk management (3–5%).

*Where the time goes* (CPU profiles, arm64). Risk management is the one program `decimal64` wins: `decimal128` carries more digits through a long chain of calculations, so its intermediate results leave the one-word fast paths. In tax preparation and telco, `decimal64` spends more in addition and in formatting, which widens it to `decimal128`. Euro conversion is about 80% formatting, so the width hardly matters; banking is mostly hash table, formatting and runtime. For these inputs 16 digits are enough: tax, telco and banking print the same output at both widths.

*Storage.* The proposal's other argument is the factor of two in storage. Microbenchmarks with the same values at both widths: sequential loops over slices keep the same `decimal128`/`decimal64` ratio from 1K values (L1) to 16M values (DRAM), being bound by arithmetic, not memory traffic; sorting 1K or 1M values takes about the same time at both widths. Only random lookups into a table show the size: `decimal64` is 2.8–3.1× faster on arm64 when its table is 12–16 MB and fits the 16 MB L2 while `decimal128`'s does not (1.7–2.2× on amd64, at its 16 MB L3); outside that window the widths are within about 15%. None of the five programs is such a workload.

Storage size alone does not need a second arithmetic type. IEEE 754-2019 separates the formats an implementation computes in from those it reads and writes: "A conforming implementation of a supported interchange format shall provide means to read and write that format using a specific encoding defined in this clause, for that format" (3.1.2), and decimal interchange formats "are defined for any multiple of 32 bits of at least 32 bits" (3.6) [1]. An application for which storage is critical can keep its values as 4-byte decimal32 or 8-byte decimal64 encodings and compute in `decimal128`, given conversions: exact when widening, one rounding when narrowing.

*Limits.* Two machines, one of each architecture; the cache window moves with cache sizes. The UW-Madison programs have small working sets; a workload over large in-memory columns, the case the proposal names, is not among them.

**Cost of each choice:** *To be written.*

**What would resolve it:** *To be written.*

---

<a id="d-2"></a>
## D-2. Operation names: IEEE 754 vs package math

**Status:** open · raised 2026-12-11 · last revised 2026-12-11

**Proposal position:** Nextafter, Ldexp, Logb, and Ilogb, following package `math` (commit 61b2b2dd72, 2026-11-15, "math/decimal: name the radix and neighbour functions as math does").

**This paper's position:** the IEEE 754-2019 operation names, capitalized for Go: NextUp and NextDown (IEEE 754-2019, 5.3.1), ScaleB and LogB (IEEE 754-2019, 5.3.3).

**Rationale:** *To be written.*

**Evidence:** *To be written.*

**Cost of each choice:** *To be written.*

**What would resolve it:** *To be written.*

---

<a id="d-3"></a>
## D-3. Canonical text form: General Decimal Arithmetic vs float64 `%g`

**Status:** open · raised 2026-12-12 · last revised 2026-12-22

**Proposal position:** the canonical text form of a decimal (`%v`, and `strconv`'s `'g'` format at precision −1) follows float64's shortest `%g` form: every coefficient digit is kept, but exponential notation is used when the adjusted exponent is below −4 or at least 6, or when the exponent is positive; the exponent has at least two digits (`1e-05`); the special values are `+Inf`, `-Inf` and `NaN`.

**This paper's position:** *To be written.*

**Rationale:** *To be written.*

**Evidence:** C's decimal floating-point formatting makes the same split between a float-like form and a quantum-preserving one, and its quantum-preserving form uses the General Decimal Arithmetic rule [2]: plain notation when the exponent is at most 0 and the adjusted exponent is at least −6, exponential notation otherwise. Measured 2026-12-12 with libdfp 1.0.17 [3] (Ubuntu package, ppc64le, GCC 15.2, POWER9): each value read with `strtod128` and written with `%DDa`, `%DDA` and `%DDg` (`strfromd128` with `%a` gave the same text as `%DDa` for every value). The Go `'g'` column is the proposal's form, measured the same day on the proposal's toolchain.

| Value | Go `'g'` | C `%DDg` | C `%DDa` | C `%DDA` | GDA to-scientific-string |
|---|---|---|---|---|---|
| 1.50 | `1.50` | `1.5` | `1.50` | `1.50` | `1.50` |
| 0.00001 | `1e-05` | `1e-05` | `0.00001` | `0.00001` | `0.00001` |
| 0.000001 | `1e-06` | `1e-06` | `0.000001` | `0.000001` | `0.000001` |
| 0.0000050 | `5.0e-06` | `5e-06` | `0.0000050` | `0.0000050` | `0.0000050` |
| 0.0000005 | `5e-07` | `5e-07` | `5e-7` | `5E-7` | `5E-7` |
| 1.2E−7 | `1.2e-07` | `1.2e-07` | `1.2e-7` | `1.2E-7` | `1.2E-7` |
| 1234567 | `1.234567e+06` | `1.23457e+06` | `1234567` | `1234567` | `1234567` |
| 1E+3 | `1e+03` | `1000` | `1e+3` | `1E+3` | `1E+3` |
| 1.20E+3 | `1.20e+03` | `1200` | `1.20e+3` | `1.20E+3` | `1.20E+3` |
| 0.00 | `0.00` | `0` | `0.00` | `0.00` | `0.00` |
| 0E−7 | `0e-07` | `0` | `0e-7` | `0E-7` | `0E-7` |
| 0E+3 | `0e+03` | `0` | `0e+3` | `0E+3` | `0E+3` |
| −Infinity | `-Inf` | `-inf` | `-inf` | `-INF` | `-Infinity` |
| −NaN | `NaN` | `nan` | `nan` | `NAN` | `-NaN` |

Over all 21 finite values tested, `%DDA` gave exactly the General Decimal Arithmetic to-scientific-string, and `%DDa` the same text with a lower-case `e`; they differ from it only in the special values, which follow C (no NaN sign or payload). `%DDg` is float's `%g`: precision 6, trailing zeros removed, so it does not keep the quantum. With an explicit precision, `%.3DDa` of 1.2345 gave `1.23`.

The split is the C standard's, not only libdfp's. C23 [6] (7.23.6.1) adds the length modifiers `H`, `D` and `DD`, which apply the `a`, `A`, `e`, `E`, `f`, `F`, `g` and `G` conversions to `_Decimal32`, `_Decimal64` and `_Decimal128` arguments, but gives a decimal rule only under `a` and `A`. With no precision, for a value (s, c, q) whose coefficient c has n significant digits: "if −(n + 5) ≤ q ≤ 0, use style f (or style F in the case of an A conversion specifier) with formatting precision equal to −q", otherwise style e with formatting precision n − 1, and "the exponent is always expressed with the minimum number of digits required to represent its value". The condition −(n + 5) ≤ q ≤ 0 is the General Decimal Arithmetic condition: exponent at most 0, adjusted exponent at least −6. A precision P below the type's precision first rounds the value to P digits in the current rounding direction for decimal operations, then applies the same rule. The `e`, `f` and `g` texts have no decimal paragraph, so `%DDg` takes binary `%g`'s rule.

That rule is where the proposal's form comes from. For `%g`, C23 says: "Let P equal the precision if nonzero, 6 if the precision is omitted, or 1 if the precision is zero. Then, if a conversion with style E would have an exponent of X: if P > X ≥ −4, the conversion is with style f (or F) and precision P − (X + 1). otherwise, the conversion is with style e (or E) and precision P − 1." Trailing zeros are then removed. The default of 6 sets both how many digits are kept and the exponent at which the notation switches, so the double 1234567.0 prints as `1.23457e+06`. Go's `%g`, and `'g'` at precision −1, replace the six digits with the shortest digits that read back as the same value but keep the switch at an exponent of 6 (`1.234567e+06`). The proposal's form keeps that switch for decimals.

A pull request against the proposal's implementation, opened 2026-12-22 as a draft [7], adds C23's form to Go without changing the canonical form: the formats `'a'` and `'A'` to `strconv.FormatDecimal` and `AppendDecimal`, and the verbs `%a` and `%A` to `fmt`, which write the General Decimal Arithmetic to-scientific-string (`'A'` with "E", `'a'` with "e", as C23's `a` does). A precision P rounds to P significant digits first, as C23 does, and the special values are the specification's (`Infinity`, `-NaN`, `sNaN42`) rather than C's. `%v` and `'g'` are unchanged. It passes the specification's to-scientific-string examples and a model written from the specification's and C23's text on 200,000 random values, on darwin/arm64 and on POWER9 with hardware DFP.

**Cost of each choice:** *To be written.*

**What would resolve it:** *To be written.*

---

## References

[1] IEEE Computer Society. *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2019. Cited: 3.1.2, 3.6, 5.3.1, 5.3.3.

[2] M. F. Cowlishaw. *General Decimal Arithmetic Specification*, version 1.70, 25 March 2009. Cited: to-scientific-string (page 19).

[3] libdfp, the Decimal Floating Point C Library, version 1.0.17: `printf` hooks for the `%H`, `%D` and `%DD` length modifiers, and `strfromd32`, `strfromd64`, `strfromd128`.

[4] go-decimal-proposal issue #48, "decimal64 vs decimal128: application benchmark measurements for design decision 6", 2026-11-23. https://github.com/marcelocantos/go-decimal-proposal/issues/48

[5] go-decimal128-app-benchmark, results/DECIMAL64.md. https://github.com/migueldecimal128/go-decimal128-app-benchmark/blob/main/results/DECIMAL64.md

[6] ISO/IEC JTC1/SC22/WG14. *Programming languages — C*, ISO/IEC 9899:2024, working draft N3220. Cited: 7.23.6.1. https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3220.pdf

[7] marcelocantos/go pull request #16, "fmt, strconv: %a and %A, a decimal exactly as stored", draft, 2026-12-22. https://github.com/marcelocantos/go/pull/16

</div>
