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

## References

[1] IEEE Computer Society. *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2019. Cited: 5.3.1, 5.3.3.

</div>
