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
| [D-1](#d-1) | Computation in decimal128 only | open | 2026-12-11 | 2026-12-11 |
| [D-2](#d-2) | Operation names: IEEE 754 vs package math | open | 2026-12-11 | 2026-12-11 |
| [D-3](#d-3) | Canonical text form: General Decimal Arithmetic vs float64 `%g` | open | 2026-12-12 | 2026-12-12 |

---

<a id="d-1"></a>
## D-1. Computation in decimal128 only

**Status:** open · raised 2026-12-11 · last revised 2026-12-11

**Proposal position:** *To be written.*

**This paper's position:** support only decimal128 for arithmetic.

**Rationale:** *To be written.*

**Evidence:** *To be written.*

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

**Status:** open · raised 2026-12-12 · last revised 2026-12-12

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

**Cost of each choice:** *To be written.*

**What would resolve it:** *To be written.*

---

## References

[1] IEEE Computer Society. *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2019. Cited: 5.3.1, 5.3.3.

[2] M. F. Cowlishaw. *General Decimal Arithmetic Specification*, version 1.70, 25 March 2009. Cited: to-scientific-string (page 19).

[3] libdfp, the Decimal Floating Point C Library, version 1.0.17: `printf` hooks for the `%H`, `%D` and `%DD` length modifiers, and `strfromd32`, `strfromd64`, `strfromd128`.

</div>
