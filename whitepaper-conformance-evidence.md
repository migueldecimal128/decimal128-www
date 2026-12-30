---
layout: default
permalink: /whitepapers/conformance-evidence.html
title: "Four Scripts, One Truth: Conformance Evidence — Decimal128"
description: "The provenance and validity of decimal128's conformance evidence — how four independent test corpora, plus a gap-filling suite of its own, reconcile bit-for-bit across eight language implementations."
heading: "Four Scripts, One Truth"
---

<div class="whitepaper" markdown="1">

### The provenance and validity of decimal128's conformance evidence

*Last updated November 2026 — see [Revision history](#revision-history).*

<div class="whitepaper-abstract" markdown="1">

*How do you know a decimal arithmetic library is correct? Not by trusting its
author. You know it the way the Rosetta Stone was decoded: by taking the same
statement, written independently in different scripts by parties who never
coordinated, and confirming they agree. decimal128 is checked against four such
scripts — from IBM's software-decimal lineage, IBM's hardware-verification
lineage, Intel's implementation lineage, and Cairo University's academic
verification research — plus a suite of its own written to cover what the four
do not. More than nine million test vectors reconcile to one answer, bit for bit,
in eight independent language implementations.*

</div>

---

## 1. The problem with "trust me"

Decimal floating-point is the arithmetic of money, tax, billing, and
measurement — domains where "close enough" is a defect, not a rounding
convenience. IEEE 754-2008 standardized three decimal formats (`decimal32`,
`decimal64`, `decimal128`); the 2019 revision carried them forward. decimal128
is the 128-bit member: 34 significant decimal digits, exponent range 10^−6143
to 10^6144. A correct implementation must not merely produce a plausible answer;
it must produce *the* answer the standard prescribes — the correctly-rounded
result, the correct sign of zero, the exact NaN payload, and the exact set of
signaled exceptions — for every operation on every input.

That is an enormous claim surface, and it cannot be discharged by the
implementer's own tests alone. An author's tests encode the author's
understanding; where that understanding is wrong, the tests are wrong in the
same direction, and they pass. The only way out is **external, independent
evidence**: test vectors authored by other people, for other implementations,
under other assumptions, that nonetheless demand the same mathematical result.

decimal128 rests its correctness claim on exactly that. This document sets out
where the evidence comes from, how much of it there is, how the sources
disagree, and why their agreement — once the disagreements are understood —
constitutes a strong validity argument.

## 2. Four independent authorities

The four external corpora are not four copies of one test suite. They come
from four distinct engineering traditions, were built for different purposes,
and encode their numbers in three incompatible notations. That independence is
the whole point; it is worth stating precisely — including, in §2.4, where it is
partial.

### 2.1 IBM / Mike Cowlishaw — the General Decimal Arithmetic testcases (`dectest`)

The decimal formats in IEEE 754 exist largely because of Mike Cowlishaw's work
at IBM. His *General Decimal Arithmetic Specification* defined the arithmetic
model — significand-and-exponent, unnormalized "cohorts," precise rounding and
exception behavior — that the standard's decimal formats adopted. The same body
of work produced the reference software (`decNumber`) behind Java's
`BigDecimal`, Python's `decimal` module, GCC's decimal support, and IBM's own
hardware decimal units.

Alongside the specification, Cowlishaw published the **General Decimal
Arithmetic Testcases**: a directive-driven conformance corpus in the `decTest`
format.

> *General Decimal Arithmetic Testcases*, Mike Cowlishaw, IBM Fellow, IBM UK
> Laboratories. Version 2.44 (24 March 2009); the corpus files used here are
> version 2.62. © IBM Corporation 2000–2009.
> [speleotrove.com/decimal](http://speleotrove.com/decimal)

The `decQuad` subset (files prefixed `dq`) targets the 128-bit decimal format
**exactly** — every argument is representable in a decimal128, precision fixed
at 34, clamping on, the same format decimal128 implements. Operands appear as
human-readable decimal strings, and separately in hexadecimal **Densely Packed Decimal
(DPD)** — the compact encoding Cowlishaw co-designed, in which three decimal
digits pack into ten bits. Rounding is named in words (`half_even`, `ceiling`,
`floor`, `down`, `half_up`, and the GDAS-only `up` and `05up`, which this
library also implements); exceptions are named as conditions (`Inexact`,
`Overflow`, `Division_by_zero`, `Invalid_operation`, and the non-signaling
`Clamped`, `Rounded`, `Subnormal`).

In this project the `decQuad` operation files, plus the multi-precision
transcendental files (`ln`, `exp`, `log10`), contribute **12,864 in-scope test
vectors across 41 files**. Of these, 12,704 pass and 160 are skipped, each with
a recorded reason: they are the places where GDAS and IEEE 754-2019 part company
(§5).

### 2.2 IBM Haifa — FPgen and the `fptest` corpus

The second corpus comes from a different discipline entirely: **hardware
verification**. IBM's Haifa Research Lab built **FPgen**, a coverage-model-based
test generator for floating-point datapaths.

> [*FPgen — A Test Generation Framework for Datapath Floating-Point
> Verification*](https://web.archive.org/web/20061018135927/http://www.haifa.il.ibm.com/projects/verification/fpgen/papers/HLDVT-2003-FPGen.pdf),
> Merav Aharoni, Sigal Asaf, Laurent Fournier, Anatoly Koifman, Raviv Nagel.
> IBM Haifa Research Labs. 8th IEEE International High-Level Design Validation
> and Test Workshop (HLDVT), 2003. The IBM Haifa project site is now defunct; it
> survives via the Internet Archive — the paper (linked above), the
> [project documentation](https://web.archive.org/web/20081006095103/http://www.haifa.il.ibm.com/projects/verification/fpgen/doc.html),
> and the
> [test-suite download page](https://web.archive.org/web/20190724031753/https://www.research.ibm.com/cgi-bin/haifa/test_suite_download.pl?first=elenag&second=webmaster)
> from which this corpus was obtained.

FPgen's purpose was to hunt the *corner cases* of IEEE 754 — the inputs where
real silicon breaks: the boundaries of rounding, the emergence of infinities and
NaNs, signed zeros, the subnormal range, clamping, and the interaction of
trailing and leading zeros with the format's cohort structure. Rather than a
fixed list, it defined "coverage models" and solved constraints to generate
vectors that provably exercise each modeled situation. The published decimal
suite (© IBM Corp. 2007) is organized by exactly these themes — its file names
are a table of contents of what breaks floating-point:

```
Decimal-Basic-Types-Inputs        Decimal-Rounding
Decimal-Basic-Types-Intermediate  Decimal-Trailing-And-Leading-Zeros-Input
Decimal-Clamping                  Decimal-Trailing-And-Leading-Zeros-Result
Decimal-Mul-Trailing-Zeros        Decimal-Underflow
Decimal-Overflow
```

The `fptest` notation is its own: single-letter exception flags (`x u o z i`), a
compact rounding code (`=0 =^ > < 0`), `Q`/`S` literals for quiet and signaling
NaNs, and — critically — a separate **trap column** that records IEEE
754-*1985* trap-handler behavior (see §5). The suite spans **roughly 37,000
lines across nine files**; the decimal64 lines are filtered out, leaving
**24,602 decimal128 vectors** — add, subtract, multiply, and divide — which run
with no skips.

### 2.3 Intel — the RDFP Math Library and `readtest.in`

The third corpus is the regression driver of a shipping **implementation**:
Intel's Decimal Floating-Point Math Library, the reference software realization
of IEEE 754 decimal in the **Binary Integer Decimal (BID)** encoding.

> *Software Implementation of the IEEE 754R Decimal Floating-Point Arithmetic
> Using the Binary Encoding Format*, Marius Cornea, Cristina Anderson, John
> Harrison, Peter Tang, Eric Schneider, Evgeny Gvozdev, Charles Tsen. ARITH-18,
> 2007 (extended in *IEEE Transactions on Computers*, 2009). See also Marius
> Cornea, *IEEE 754-2008 Decimal Floating-Point for Intel Architecture
> Processors*, ARITH-19, 2009.

BID is the *other* standard interchange format — the alternative to DPD — in which the
significand is stored as a plain binary integer. Intel's library — `libbid` — is
its de-facto reference implementation; GCC incorporates that same Intel code for
its own decimal support, and Bloomberg's BDE vendors it as the back end of its
`bdldfp::Decimal128` type. The corpus used here is that library's own
regression input, `TESTS/readtest.in` from `IntelRDFPMathLib20U4` (© Intel Corp.
2007–2025, BSD-style license). Operands are **hex-BID** bit patterns, exceptions
a **hex flag byte**, rounding an **integer code** (`0`–`4`). The file carries
about **127,000 lines** covering `bid32`/`bid64`/`bid128` across the full
operation set. Of Intel's decimal128 operations, every one this library also
provides is retained: arithmetic, fused multiply-add, square root, remainder,
the quiet and signaling comparisons, total order, min/max, quantize and
`sameQuantum`, rounding to integral, `logB`/`scaleB`, `nextUp`/`nextDown`,
classification predicates, string parsing, conversions from and to 64-bit
integers, and the transcendentals `exp`, `exp10`, `expm1`, `log`, `log10`,
`log1p` and `pow`. Everything else is excluded, each with a recorded reason:
Intel's further transcendental extensions (trigonometric and hyperbolic
functions, `erf`, gamma, `cbrt`, `hypot`, `exp2`, `log2`, …), conversions to the
binary formats and to the other decimal widths, and conversions to 8-, 16- and
32-bit integers. That leaves **28,149 in-scope vectors**: 24,875 pass, and
3,274 are skipped. Almost all of the skips (3,222) are one family that is out of
scope rather than in dispute — `lrint`/`lround` lines that Intel runs with a
32-bit `long` result. The remaining 52 are genuine disagreements, listed in §5.

### 2.4 Cairo University — Sayed-Ahmed and Fahmy's decimal verification vectors

The fourth corpus comes from academic research into *how to verify* decimal
hardware. At Cairo University, Amr Sayed-Ahmed, supervised by Hossam A. H.
Fahmy, built five constraint-solving test generators — for add/subtract,
multiply, fused multiply-add, square root, and divide — and published the
decimal128 vectors they produce.

> [*Verification of Decimal Floating-Point Operations*](https://github.com/migueldecimal128/decimal128-resources/blob/main/rosetta/cairo/doc/2011_06_vdfp.pdf),
> Amr A.-F. R. Sayed-Ahmed, MSc thesis (supervisor Hossam A. H. Fahmy), Faculty
> of Engineering, Cairo University, 2011. The thesis and
> [the vectors](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta/cairo) were obtained from Fahmy's *Arithmetic operations
> debugging and verification* page at Cairo University
> (eece.cu.edu.eg/~hfahmy/arith_debug/); the vectors are free to use for any
> purpose, with credit to the authors requested. Provenance, checksums and
> format are recorded in the corpus [README](https://github.com/migueldecimal128/decimal128-resources/blob/main/rosetta/cairo/README.md).

This corpus is related to the IBM Haifa one, and the relationship should be
stated plainly. It writes its vectors in FPgen's notation and organizes them by
FPgen-style coverage models (rounding, sticky bit, cancellation, trailing zeros,
overflow, underflow, clamping, and so on). But the generators are new and
separately written. The thesis was motivated by limits in FPgen's decimal
algorithms: they could not solve simultaneous constraints on the inputs and the
unbounded intermediate result, and had no algorithms at all for fused
multiply-add or square root. Sayed-Ahmed's engines solve those constraints
directly. Each vector is built by choosing the intermediate result a corner case
needs and solving for operands that produce it, so the expected answers come out
of the generators' own arithmetic, not from running another decimal library.
The format is shared with §2.2; the authors, the solvers, and the expected
answers are not.

The best evidence of that independence is what the vectors caught. The
generators were built to verify SilMinds' commercial decimal hardware cores,
under an EU-funded Egyptian project, and they found bugs in all five of its
designs. They also found bugs in the fused multiply-add and square root of
IBM's `decNumber` 3.68 — Cowlishaw's own reference library, the lineage behind
§2.1. The thesis prints one of each, both in decimal64. A fused multiply-subtract
for which `decNumber` returned `−5967184560400000E271` instead of the correct
`−5967184560399999E271`, and a square root rounded toward −∞ for which it
returned `…991E20` instead of `…990E20`: in both, the last digit was rounded the
wrong way. Cowlishaw cooperated with the work and agreed to the results being
published. A corpus that can find errors in the reference implementation of
another corpus's lineage is not an echo of it.

The thesis is also candid about the method's limits: generated test vectors can
find bugs but cannot prove their absence. It suggests that square root and
divide, which hardware computes iteratively, may ultimately need formal
verification as well.

Its distinguishing feature is **depth**. Six decimal128 sets — add/subtract,
multiply, fused multiply-add (`a·b + c` and `a·b − c`), two divide sets, and
square root — contribute **8,945,188 vectors across 110 files**, about 4.4
million of them for fused multiply-add alone. Each file was checked against the
authors' published MD5 checksums before use. Before import, every vector was
also checked independently against Python's `decimal` module (value, exponent,
sign, and flags, in all five rounding modes); all 8,945,188 agree. This corpus
runs with **no skips**.

The depth is concentrated, though. The Cairo vectors cover six operations
deeply and nothing else: no conversions, comparisons, quantize, or
transcendentals. They raise confidence that those six operations are correct.
They do not widen what is covered; the other three corpora and the `native`
suite still carry that.

### 2.5 The gap-filling suite — hand-authored `native` cases

Four external corpora, however independent, still share a blind spot: they test
what their authors thought to test. A further suite, **`native`**, is authored
directly against the decimal128 API to cover what the external corpora do not —
the NaN-*propagating* `min`/`max` variants, specific string `FormatStyle`s,
hand-built NaN payloads, predicate queries (`isQNaN`, `isFinite`), the
raw-bits accessors, conversions from decimal64 in both encodings, the GDAS
`up` and `05up` rounding directions, and the transcendentals the external
corpora barely touch (`pown`, `rootn`, `compound`, and sweeps and stress sets
for the logarithms and exponentials). Depending on the port, these come to
**about 97,000 to 105,000 cases across 45 or 46 files**; a few
transcendental files run only where a port implements that function natively.
They are held to a stricter standard than the corpus paths: they permit *no*
skips.

## 3. One canonical language

Four scripts, three notations. To compare them they must be decoded into one.
The **Rosetta harness** (`Rosetta.md`) does this: four parsers
translate their native encodings — DPD hex, BID hex, decimal strings, letter
flags, hex flag bytes, five different rounding vocabularies — into a single
neutral test-case record of *operation, rounding, operands, expected result,
expected flags*. The Cairo corpus reuses the FPgen parser, which needs only
two additions: Cairo spells ties-to-away `h>` where `fptest` writes `=^`, and it
adds the fused multiply-*subtract* token `*-`. From there, one dispatch core
runs every vector the same way.

The decode is deliberately total and auditable. Every operator token that
appears in any corpus must be explicitly classified as **included** (mapped to a
tested operation) or **excluded** (declined, with a written reason); a token in
neither fails the build. This means the corpora cannot silently drift out of
coverage: refresh Intel's `readtest.in` with a new operation and the harness
refuses to build until a human decides whether it is in scope. The set of
included operations *is* the coverage report.

## 4. Comparison is bit-for-bit

The comparison bar is the strongest available: **bitwise equality of the
result** (`d128_bitwiseEQ`), not "within one unit in the last place," not "equal
as numbers." Two decimal128 values that are numerically equal but differ in
cohort (say `1.0` versus `1.00`), or in the sign of a zero, or in a NaN payload,
are treated as **different** — because under the standard they *are* different,
and a correct operation must produce the specific one prescribed. Alongside the
value, the **exact set of signaled exceptions** is compared as a canonical
string, so a missing or spurious `inexact` flag is a failure just as a wrong
digit is.

This is a far harder target than numerical agreement, and it is applied
uniformly to all five sources. It is what elevates the exercise from "the
answers are about right" to "the answers are exactly, reproducibly, the standard
ones."

## 5. Where the sources disagree — and why that strengthens the case

Independent authorities do not agree on everything, and a validity argument that
hid the disagreements would be worthless. decimal128's do not hide them; each
divergence is understood, documented, and reconciled by an explicit,
narrowly-scoped rule — never by relaxing the comparison. The disagreements are,
in fact, evidence *for* independence: identical corpora would not diverge.

- **GDAS versus IEEE 754-2019 (`dectest`).** Cowlishaw's testcases encode the
  General Decimal Arithmetic Specification, and on a few points GDAS and the 2019
  standard differ. Where they do, this library follows IEEE 754-2019 and the
  160 affected dectest vectors are skipped, each with its reason recorded. In
  GDAS, `abs` and `minus` are arithmetic (`minus` is `0 − x`, which quiets a
  signaling NaN); in 754-2019 they are sign-bit operations (20 vectors). The
  Given a signaling NaN and a number, dectest's older min/max files expect a
  quiet NaN, but the 754-2019 `minimumNumber`/`maximumNumber` operations return
  the number and signal *invalid* (80). A
  `remainder` that GDAS rejects as *Division_impossible* is exact under 754-2019
  §5.3.1 (14). `scaleB` here takes an integer exponent, so dectest's non-integer
  and out-of-range second operands do not apply (42). The rest are three
  string-syntax cases and one `log10` operand with 35 digits: `decNumber`
  takes the logarithm of the unrounded operand, but a decimal128 must round it
  to exactly 1 on input, so its `log10` is 0.

- **NaN propagation.** When an operation has two NaN inputs, which one
  propagates? The IBM/Cowlishaw corpora follow the General Decimal Arithmetic
  rule ("a signaling NaN is preferred, otherwise the first"); Intel's library
  follows "the first NaN wins." decimal128 implements the standard/GDAS
  behavior, and the harness rewrites *Intel's* expectations to that rule in a
  single Intel-only NaN-normalization step. The library is not bent to match a
  vendor; the vendor's differing convention is translated at the seam.

- **Trap-wrapped results (`fptest`).** The FPgen corpus predates the modern
  default-exception model: where an overflow or underflow trap is enabled, it
  records the IEEE 754-*1985* trap handler's **wrapped** value — the true result
  with its exponent biased by ±9216 (three-halves of Emax) so it stays
  representable for a handler to inspect. A 754-2019 default-handling library
  instead delivers ±∞ or a subnormal. Rather than discard these ~900 vectors,
  the harness *un-wraps* them — rescaling by the known bias re-applies the same
  rounding and range-clamp the operation performed — and they then reconcile
  **bit-for-bit**. A historical convention becomes recovered coverage, not a
  skip.

- **Tininess detection (`fptest`).** For decimal, IEEE 754 mandates detecting
  underflow **before** rounding. Some legacy FPgen underflow lines carry
  tininess-*after*-rounding expectations (a binary-centric habit). Here the
  standard is not negotiable: the library detects tininess before rounding, and
  the small set of non-conforming legacy lines is filtered rather than
  weakening the flag comparison for everyone.

- **Intel's remaining disagreements (`intel`).** Apart from the transcendental
  flags below, 23 Intel vectors are skipped as disagreements, each with its
  reason recorded. Four (one `fma`, three min/max) expect a canonical negative
  quiet NaN that matches neither Intel's own NaN rule nor the GDAS one. Eleven
  are malformed strings such as `1..` or `INFi`: Intel returns NaN without a
  flag, while this library also signals *invalid*, as a failed conversion
  should. Eight are `pow` cases: an exact result (`pow(−1, −3)`) flagged
  inexact, an expected value with 20 digits instead of 34, a different exponent
  for a zero result, and one line with a missing operand.

- **Transcendental flags (`intel`).** Intel's `exp` and `exp10` are
  faithfully-rounded transcendental *extensions* — beyond the operations IEEE
  754-2019 requires of decimal, where exact flags are recommended rather than
  required. Two families of Intel vectors carry flags that differ from those of
  the exactly computed result: `exp` of a tiny nonzero input rounds to exactly
  `1.0` and is marked *exact* (the exactly computed result is inexact, and this
  library signals it); and `exp10` results that flush to ±0 or ±∞ are marked
  *inexact only*, without the underflow/overflow flag that IEEE 754 pairs with
  inexact in those cases. On these ~29 vectors the *value* agrees and only the
  flags differ, so they are line-skipped rather than reconciled. The flag
  differences are confined to `exp`/`exp10`:
  `sqrt` — the one IEEE-*required*, correctly-rounded operation among these — and
  Intel's own `log`, `log10`, `expm1` and `log1p` all match this library
  bit-for-bit, with no skips at all.

- **Fused multiply-subtract and a NaN's sign (`cairo`).** decimal128 has no
  separate multiply-subtract entry point, so the harness composes Cairo's
  `a·b − c` as `fma(a, b, −c)`. The obvious composition negates `c`
  unconditionally, and that disagrees with the corpus when `c` is a NaN: Cairo
  expects the NaN to come through with its original sign. IEEE 754-2019 (§6.3)
  leaves the sign of a NaN result unspecified, so neither answer is wrong by the
  standard. The harness follows the corpus and negates `c` only when it is not
  a NaN. This is a choice about how a test composes an operation the library
  does not provide, not a change to the library's arithmetic.

- **Corpus errata.** The authorities are candid that their suites are imperfect.
  Cowlishaw's testcases state plainly that they are "experimental ('beta'
  versions), and they may contain errors … achieving the same results as the
  tests here is not a guarantee that an implementation complies with any
  Standard." In that spirit, one FPgen overflow file required correction before
  its expectations were internally consistent; it is retained under a name that
  records the fact (`Decimal-Overflow-correctedByMTH`). Two Cairo files arrived
  damaged at the source — they match the authors' own published checksums, so
  the damage predates download. In one fused multiply-add file a 16 KB run of
  `#` characters overwrote about a hundred vectors, leaving two unparseable
  fragments; one square-root file contains a line with no operand. Those three
  lines are deleted, and the before-and-after checksums are recorded. Errata are
  handled in the open, at the level of individual vectors, with the reasoning
  attached.

Everything else — the overwhelming majority — agrees with no adjustment at all.

## 6. Three more layers of self-consistency

External agreement is the core of the argument; three internal checks reinforce
it.

- **Ladder-sibling identity.** Most arithmetic operations exist in several
  internal forms that must, by construction, agree: the general
  context-threaded form, an explicit-rounding form, a ties-to-even fast form,
  and a no-exception "quiet" form. For every result-bearing vector — regardless
  of which corpus it came from — the harness recomputes through each applicable
  sibling and asserts **bit-identity** with the primary result. A discrepancy
  reveals a forwarding or rounding bug even on inputs where the corpus value
  itself happened to match.

- **Public-API replay.** The entire corpus is run a *second* time through each
  port's public `Decimal128` wrapper — separate construction, separate method
  surface, separate flag plumbing — and checked for the same results. Correct
  internals reached through a broken public API would still be a broken library;
  this closes that gap.

- **Primitive-layer oracles.** Beneath the operation level, each port
  independently verifies the low-level unsigned 128-/256-bit kernels (the
  multiply, divide, and `divPow10` reciprocal-multiply routines) by whatever
  reference is most trustworthy in that language. Most ports compare the kernels
  against an established big-integer library: Java against `java.math.BigInteger`,
  Go against `math/big`, C against GMP (`mpz_t`), and Kotlin and Swift against
  their own portable big-integer packages (`bigint-kotlin`, run from common test
  code so the check also covers the JavaScript and WebAssembly targets, and
  `bigint-swift`) — with `bigint-kotlin` in turn cross-checked against
  `java.math.BigInteger` on the JVM. Two ports instead prove the kernels
  algebraically against themselves: Rust reconstructs the dividend from the
  returned quotient and remainder and asserts the defining inequalities, and Zig
  checks each result against native ultra-wide-integer (`u512`) arithmetic. C#
  carries no separate primitive suite; its kernels are exercised entirely through
  the full corpus and public-API replays above. A defect in any of these kernels
  would surface as a Rosetta divergence, but these targeted oracles localize it to
  the exact primitive at fault.

## 7. The result: nine million agreements, eight times over

After decoding, filtering to decimal128, and applying the §5 handling, the
runnable core corpus in each port is about **163,000 to 171,000 vectors**
(depending on how many `native` files the port runs) from dectest, `fptest`,
Intel and `native` together, of which 3,434 are skipped. Cairo adds
**8,945,188** more, for a core corpus of about **9.1 million**. The public-API replay (§6) then runs that
corpus a second time. Every port checks its run against a shared table of
expected per-file counts, so a vector cannot silently drop out. And
this is not one program's success:
decimal128 is implemented **eight independent times** — in C, Swift, Java,
Kotlin, Rust, Go, C#, and Zig — from a shared architecture but with genuinely
different code, compilers, and numeric primitives, all reading the *same* shared
corpus. That corpus passes, bit for bit, in every one. The most recent full
run, on 30 November 2026, produced the expected count for every file in every
port, through both the core and the public-API runners, with no failures.

Stack the claims:

- **Four independent external authorities** — Cowlishaw/IBM software decimal,
  IBM Haifa hardware verification, Intel BID implementation, Cairo University
  verification research — plus a gap-filling suite of the project's own.
- **Three incompatible encodings** — DPD, BID, and decimal strings — so an
  encode/decode error cannot masquerade as a correct result across sources.
- **Two NaN-propagation philosophies, two exception-model eras, and two
  specifications (GDAS and IEEE 754-2019)**, each reconciled explicitly rather
  than papered over.
- **The strictest comparison available** — full bitwise value equality plus
  exact exception flags.
- **~9.1 million vectors**, agreeing **bit-for-bit**, across **eight independent
  implementations**, reinforced by internal ladder-sibling identity and a
  full public-API replay.

The size of that number needs one caveat. Almost all of it is the Cairo corpus,
and Cairo covers six operations. The headline figure measures how hard
those six operations have been pushed, not how many operations have been
tested. Breadth still comes from the other corpora and from the explicit
include/exclude coverage report described in §3.

No single one of these would be conclusive. Together they make the proposition —
*decimal128 computes the result IEEE 754 prescribes* — about as thoroughly
externally corroborated as a software arithmetic library can be.

## 8. Reproducibility

The evidence is public and re-runnable. The corpora are redistributed verbatim
in the [`decimal128-resources`](https://github.com/migueldecimal128/decimal128-resources) repository under
[`rosetta/`](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta) — [`cairo`](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta/cairo), [`dectest`](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta/dectest),
[`fptest`](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta/fptest), [`intel`](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta/intel), and [`native`](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta/native) — with each source's original
license and copyright preserved; the Cairo files are stored with the authors'
MD5 checksums and a copy of the thesis that documents them. The per-source operator maps
(the include/exclude coverage report of §3) and the expected per-file vector
counts every port must reproduce are in the same directory. Every port consumes that repository as a pinned submodule
and runs the Rosetta harness as part of its ordinary test suite, so any reader
can reproduce the bit-for-bit agreement from source. The harness itself is
described in `Rosetta.md`; the operations it exercises are
enumerated in `CoreFunctionMap.md` and `WrapperFunctionMap.md`.

Claims about correctness should be checkable by strangers. These are.

---

### Sources

- Mike Cowlishaw. *General Decimal Arithmetic Specification* and *General
  Decimal Arithmetic Testcases* (v2.44/2.62). IBM. speleotrove.com/decimal.
- M. Aharoni, S. Asaf, L. Fournier, A. Koifman, R. Nagel.
  [*FPgen — A Test Generation Framework for Datapath Floating-Point
  Verification.*](https://web.archive.org/web/20061018135927/http://www.haifa.il.ibm.com/projects/verification/fpgen/papers/HLDVT-2003-FPGen.pdf)
  IBM Haifa Research Labs, HLDVT 2003. Project site (via the Internet Archive):
  [documentation](https://web.archive.org/web/20081006095103/http://www.haifa.il.ibm.com/projects/verification/fpgen/doc.html),
  [test-suite download](https://web.archive.org/web/20190724031753/https://www.research.ibm.com/cgi-bin/haifa/test_suite_download.pl?first=elenag&second=webmaster).
- A. A.-F. R. Sayed-Ahmed (supervisor H. A. H. Fahmy). *Verification of
  Decimal Floating-Point Operations.* MSc thesis, Faculty of Engineering, Cairo
  University, 2011. [Thesis (copy)](https://github.com/migueldecimal128/decimal128-resources/blob/main/rosetta/cairo/doc/2011_06_vdfp.pdf);
  [test vectors (copy)](https://github.com/migueldecimal128/decimal128-resources/tree/main/rosetta/cairo); originally published at
  eece.cu.edu.eg/~hfahmy/arith_debug/.
- M. Cornea, C. Anderson, J. Harrison, P. Tang, E. Schneider, E. Gvozdev,
  C. Tsen. *Software Implementation of the IEEE 754R Decimal Floating-Point
  Arithmetic Using the Binary Encoding Format.* ARITH-18, 2007;
  *IEEE Trans. Computers*, 2009. Intel Decimal Floating-Point Math Library
  (`IntelRDFPMathLib`).
- *IEEE Standard for Floating-Point Arithmetic*, IEEE 754-2008 and 754-2019.

### Revision history

- **November 2026.** Added the Cairo University decimal128 vectors (Sayed-Ahmed
  and Fahmy) as a fourth external authority (§2.4), with their handling in §3
  and §5; the core corpus grows to about 9.1 million vectors. The other figures
  are brought up to date with the current corpus: per-source counts and skips
  (§2), the wider set of Intel operations now run, including `pow`, `expm1` and
  `log1p` (§2.3), the GDAS `up` and `05up` rounding directions (§2.1), the larger
  `native` suite (§2.5), and the GDAS-versus-2019 and other Intel disagreements
  (§5). The title changes from *Three Scripts, One Truth* to *Four Scripts, One Truth*,
  and the hand-authored suite moves from §2.4 to §2.5. The previous version is
  preserved at commit
  [`2d96814`](https://github.com/migueldecimal128/decimal128-www/blob/2d96814aa22f72640be817dfa4a68766e4da3958/whitepaper-conformance-evidence.md).
- **Original publication.** *Three Scripts, One Truth.*

</div>
