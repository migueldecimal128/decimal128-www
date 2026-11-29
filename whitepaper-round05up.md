---
layout: default
permalink: /whitepapers/round05up.html
title: "Round05Up: The Missing Rounding Direction in IEEE 754 Decimal Floating-Point Arithmetic — Decimal128"
description: "Round05up preserves the information needed for a correct second rounding, enabling arithmetic at native decimal128 precision followed by correctly rounded results at any coarser precision or quantum. This paper argues for its inclusion in IEEE 754."
heading: "Round05Up (The Missing Rounding Direction in IEEE 754 Decimal Floating-Point Arithmetic)"
---

<div class="whitepaper" markdown="1">

<div class="whitepaper-abstract" markdown="1">

**Abstract.** IEEE 754-2008 introduced decimal floating-point formats and established five rounding directions, but it omitted a rounding direction of considerable mathematical and practical importance: *round-05up*, also known as *round for reround*. Unlike the conventional rounding directions, round05up preserves the information needed to round a result correctly a second time, to a shorter precision or a coarser quantum. It enables arithmetic at native decimal floating-point precision without double-rounding errors, whenever the conditions for rerounding are satisfied, and without carrying auxiliary rounding information between operations. The technique was documented in IBM patent applications predating IEEE 754-2008 and implemented in commercial decimal floating-point hardware. Mike Cowlishaw incorporated it into the General Decimal Arithmetic Specification (GDAS) in July 2008, shortly after IEEE 754-2008 was approved, yet it remains absent from IEEE 754-2019. This paper examines its mathematical properties, its applicability across operations, its historical development and patent history, and its efficient software implementation, and argues for its inclusion in a future revision of IEEE 754.

**Keywords:** decimal floating-point, IEEE 754, decimal128, rounding direction, double rounding, round-05up, round for reround, GDAS.

**Terminology.** Rounding directions in this paper are named exactly as IEEE 754-2019 names its rounding-direction attributes: `roundTiesToEven`, `roundTiesToAway`, `roundTowardPositive`, `roundTowardNegative` and `roundTowardZero` [IEEE 754-2019]. GDAS names the additional direction *round-05up* [Cowlishaw 2009]; this paper writes it *round05up*. IBM's hardware documentation calls it *Round to Prepare for Shorter Precision*, and its patent literature *round for reround*.

</div>

---

## 1. Introduction

IEEE 754 defines five rounding directions for decimal floating-point arithmetic [IEEE 754-2019]:

- `roundTiesToEven`
- `roundTiesToAway`
- `roundTowardZero`
- `roundTowardPositive`
- `roundTowardNegative`

Each determines how an exact mathematical result is mapped onto a representable floating-point value. None provides a universal guarantee that an intermediate rounded result can subsequently be rounded to a shorter precision using any of the five standard rounding directions and produce the same numerical result as direct rounding.

This limitation is particularly relevant to languages providing native decimal floating-point types such as decimal128. Financial applications frequently require results rounded to two digits to the right of the decimal point, as is customary for currencies such as the US dollar and the euro.

Round05up is not simply an alternative preference for selecting a nearby representable value. It is a mechanism for preserving information necessary for a subsequent rounding decision.

## 2. The Double-Rounding Problem

Consider an exact numerical result of 1.2451 that must ultimately be rounded to two digits to the right of the decimal point using `roundTiesToEven`.

Direct rounding produces 1.25. However, if the result is initially rounded to three digits to the right of the decimal point using `roundTiesToEven`, the intermediate result is 1.245. Subsequent rounding to two digits produces 1.24. The final result is incorrect by one cent.

| Rounding method | Intermediate result | Final result |
|---|---:|---:|
| Direct rounding | — | 1.25 |
| `roundTiesToEven` followed by `roundTiesToEven` | 1.245 | 1.24 |
| round05up followed by `roundTiesToEven` | 1.246 | 1.25 |

### 2.1 Loss of rounding information

During a conventional rounding operation, information about the discarded portion of the significand is customarily maintained in a *sticky bit*.

In binary arithmetic, the sticky bit is the logical OR of all bits beyond the explicitly retained rounding bits. In decimal arithmetic, the equivalent indication records whether any of the corresponding discarded decimal digits are nonzero.

Although expressed differently, these definitions are mathematically equivalent. A discarded decimal coefficient contains a nonzero decimal digit if and only if its binary integer representation contains a nonzero bit. In either case, the sticky bit is a single binary bit indicating whether the discarded portion is nonzero. Thus, the sticky bit has precisely the same logical meaning in binary and decimal arithmetic. This equivalence concerns the numerical value of the discarded portion, not the raw bits of an arbitrary encoding.

This information is available to the rounding machinery but is not ordinarily preserved in the resulting floating-point representation.

Conventional rounding transforms 1.2451 into 1.245, losing the information that the original value was greater than the apparent halfway value. The subsequent rounding operation cannot distinguish a genuine halfway value from one created by the preceding rounding operation.

Round05up embeds the effect of the sticky bit into the numerical result itself. It ensures that an ordinary inexact intermediate result cannot have zero or five as its least significant retained decimal digit. Consequently, information necessary for correct subsequent rounding survives without a separate sticky bit, additional metadata, or access to floating-point status flags.

### 2.2 Double rounding with directed rounding

Double-rounding errors are not confined to rounding to nearest. Consider 1.2301, which must ultimately be rounded to two digits to the right of the decimal point using `roundTowardPositive`.

| Rounding method | Intermediate result | Final result |
|---|---:|---:|
| Direct rounding | — | 1.24 |
| `roundTowardZero` followed by `roundTowardPositive` | 1.230 | 1.23 |
| round05up followed by `roundTowardPositive` | 1.231 | 1.24 |

Once again, round05up preserves the information necessary for the correct final rounding decision.

### 2.3 Increasing precision does not eliminate the problem

Although these examples use deliberately short intermediate precisions for clarity, the same mathematical problem exists when performing arithmetic at decimal128's native precision of 34 significant decimal digits. Increasing intermediate precision may reduce the frequency of double-rounding errors but does not eliminate them.

Round05up eliminates this class of error subject to the necessary precision and representability constraints, rather than merely reducing its frequency.

## 3. Definition of Round05Up

GDAS defines round-05up as rounding toward zero except when the least significant retained digit would be zero or five, in which case an inexact result is rounded away from zero [Cowlishaw 2009].

1. Truncate the exact mathematical result to the available precision.
2. Determine whether any discarded information is nonzero.
3. If truncation is inexact and the least significant retained decimal digit is zero or five, increment the magnitude of the retained coefficient by one.
4. Otherwise, leave the truncated result unchanged.

An exact result is never numerically modified. For an unsigned integer coefficient, the essential algorithm is:

```c
if (inexact && coefficient % 5 == 0)
    coefficient++;
```

The following examples use an intermediate result with three digits to the right of the decimal point and a final result with two.

| Exact result | round05up intermediate | Final rounding direction | Correct final result |
|---:|---:|---|---:|
| 1.2451 | 1.246 | `roundTiesToEven` | 1.25 |
| 1.2449 | 1.244 | `roundTiesToAway` | 1.24 |
| 1.2399 | 1.239 | `roundTowardZero` | 1.23 |
| 1.2301 | 1.231 | `roundTowardPositive` | 1.24 |
| −1.2301 | −1.231 | `roundTowardNegative` | −1.24 |
| 1.2450 | 1.245 | `roundTiesToEven` | 1.24 |
| 1.2450 | 1.245 | `roundTiesToAway` | 1.25 |

The last two examples demonstrate that exact intermediate results remain unchanged, preserving genuine halfway cases. Zero identifies a potential exact boundary at a shorter precision; five identifies a potential halfway boundary. Round05up prevents an ordinary inexact intermediate result from falsely appearing to lie on either boundary.

## 4. Mathematical Foundation

### 4.1 The rerounding property

Let Rₚ⁰⁵(x) denote rounding x to p decimal significant digits using round05up, and Rqᵐ(x) denote rounding x to q decimal significant digits using an IEEE 754 rounding direction m.

For q < p, subject to compatible exponent ranges and representability constraints:

**Rqᵐ(Rₚ⁰⁵(x)) = Rqᵐ(x)**

This property holds for all five IEEE 754 rounding directions. Only one additional decimal digit of intermediate precision is required. Consequently, decimal128 can support correctly rounded numerical results at shorter significant-digit precisions from 1 through 33 digits, subject to the stated constraints.

The same principle applies to rounding to a prescribed quantum when the final rounding grid is at least one decimal digit coarser than the intermediate grid.

### 4.2 Preservation of rounding boundaries

For directed rounding, the essential information is whether the exact result lies on a final rounding boundary or strictly between boundaries. For rounding to nearest, the essential information additionally includes whether the exact result lies below, exactly on, or above the midpoint.

When the intermediate precision contains at least one additional decimal digit, every such boundary is representable at the intermediate precision, assuming compatible exponent ranges. A coefficient corresponding to a final rounding boundary ends in zero. A midpoint coefficient ends in five when exactly one additional digit is retained, or in zero when more than one additional digit is retained.

Round05up ensures that an ordinary inexact intermediate result cannot terminate in either digit. It changes a truncated coefficient by at most one unit in the last retained digit. Because the increment occurs only when the retained coefficient ends in zero or five, it cannot move an inexact value across a final rounding boundary or midpoint.

Thus, the intermediate result preserves the position of the exact result relative to every boundary relevant to the subsequent rounding decision. Exact intermediate results are preserved unchanged. The argument applies symmetrically to negative values.

### 4.3 Preservation of information without auxiliary state

There is no requirement to retain a separate sticky bit, inexact status flag, floating-point status register, additional metadata, or wider representation to carry the intermediate result between operations. Internal computation may still require additional precision to achieve correct rounding.

The intermediate result can be stored, transmitted, or retained while unrelated computations are performed. This characteristic is particularly important in programming languages where floating-point status flags are not available through portable interfaces. Even where available, such flags generally describe accumulated exceptional conditions rather than information intrinsically associated with an individual result.

Round05up does not necessarily encode a separately recoverable sticky bit. Rather, it preserves the effect of discarded nonzero information on subsequent rounding decisions.

## 5. Applicability Across Computational Operations

The mathematical properties of round05up are independent of the operation producing the exact mathematical result. Its applicability extends to every operation for which a correctly rounded numerical result is defined.

| Operation category | Representative operations |
|---|---|
| Basic arithmetic | Addition, subtraction, multiplication, division |
| Fused arithmetic | Fused multiply-add |
| Roots | Square root, cube root, nth root |
| Exponentiation | pow, pown |
| Financial functions | Compound interest |
| Elementary functions | Exponential, logarithmic and trigonometric functions |
| Conversions | Conversion from higher-precision representations |

### 5.1 Examples across arithmetic operations

In each example, the intermediate result is rounded to three digits to the right of the decimal point and the final result to two using `roundTiesToEven`.

| Operation | Exact result | Conventional intermediate | Conventional final | round05up intermediate | Correct final |
|---|---:|---:|---:|---:|---:|
| 1.20 + 0.0451 | 1.2451 | 1.245 | 1.24 | 1.246 | 1.25 |
| 1.30 − 0.0549 | 1.2451 | 1.245 | 1.24 | 1.246 | 1.25 |
| 12.451 × 0.1 | 1.2451 | 1.245 | 1.24 | 1.246 | 1.25 |
| 12.451 ÷ 10 | 1.2451 | 1.245 | 1.24 | 1.246 | 1.25 |
| √1.55027401 | 1.2451 | 1.245 | 1.24 | 1.246 | 1.25 |
| FMA(1.2, 1.03, 0.0091) | 1.2451 | 1.245 | 1.24 | 1.246 | 1.25 |

The first rounding, which produces the intermediate result, must itself be a correct round05up rounding of the exact result. Applying round05up to an insufficiently accurate approximation does not establish the rerounding guarantee. This is particularly important for transcendental functions, whose implementations may require adaptive internal precision or rigorous error bounds.

### 5.2 Arithmetic at Native Floating-Point Precision

Programming languages increasingly provide, or are considering providing, native decimal floating-point types alongside their existing binary floating-point types.

Just as binary64 provides 53 bits of significand precision, decimal128 provides 34 decimal digits of significand precision.

However, applications frequently require control over the precision or quantum of an individual result. For example, interest and tax calculations may be required to be rounded to the cent in accordance with applicable laws, regulations, or contractual obligations.

Without round05up, an application cannot generally rely upon performing an arithmetic operation at native decimal128 precision and subsequently rounding the result to the required quantum using an arbitrary IEEE 754 rounding direction.

Alternative solutions include variable-precision arithmetic, retaining additional internal rounding information, operation-specific target-precision interfaces, wider intermediate representations, or specialized algorithms.

Round05up provides a uniform solution that allows arithmetic operations to be performed at native floating-point precision without requiring advance knowledge of the application's final rounding requirements.

### 5.3 Financial applications

Financial computations frequently require rounding to a prescribed quantum rather than a prescribed number of significant digits. Examples include monetary settlement, tax calculations, interest calculations, foreign exchange, securities valuation, insurance calculations, and financial reporting.

For currencies such as the US dollar and euro, monetary results are customarily expressed using two digits to the right of the decimal point. The final quantum and rounding direction may be dictated by applicable laws, regulations, or contractual obligations rather than the native precision or default rounding direction of the computational environment.

Round05up permits operations to be performed at native decimal128 precision and subsequently rounded to an application-defined quantum, provided the final rounding grid is sufficiently coarser and the necessary representability conditions are satisfied. This capability can be essential to legal and regulatory compliance.

### 5.4 Limitations

Round05up does not eliminate accumulated numerical errors across a sequence of distinct arithmetic operations. Its guarantee concerns successive roundings of the same exact mathematical result. It does not make separately rounded multiplication and addition equivalent to fused multiply-add, nor eliminate cancellation errors or errors introduced by insufficiently accurate approximations.

Numerical equivalence does not necessarily imply identical preferred exponents, quantum representations, exception flags, or other representational characteristics. Overflow, underflow, subnormal results, and exponent clamping require explicit consideration. The intermediate representation must preserve the boundaries relevant to the final rounding operation.

## 6. Historical Development

The development of round05up predates IEEE 754-2008. On August 31, 2004, IBM filed a patent application entitled *Decimal rounding mode which preserves data information for further rounding to less precision*, naming Eric Schwarz and Martin Schmookler as inventors. The application was publicly disclosed on March 2, 2006, as US20060047738A1 [US 2006/0047738]. After a final rejection in December 2007, IBM filed a notice of appeal in April 2008, but the application was ultimately abandoned; the USPTO issued its notice of abandonment on January 23, 2009.

IBM implemented the technique in decimal floating-point hardware. The Power ISA (version 2.05 and later) and the z/Architecture decimal floating-point facility both name the mode *Round to Prepare for Shorter Precision* [Power ISA; z/Architecture]; IBM's patent literature also uses the term *round for reround*. The POWER6 processor, introduced in 2007, was the first commercial hardware implementation of IEEE 754r decimal floating-point formats and supports this rounding mode [Eisen et al. 2007].

The GDAS test specification incorporated 05up rounding in Version 2.40, dated May 22, 2007 [Cowlishaw decTest changes]. A second IBM patent family directed toward decimal floating-point instructions operating in round-for-reround mode claims priority from March 1, 2007 [US 12,223,290]. IEEE 754-2008 was approved in June 2008 [IEEE 754-2008].

### 6.1 The July 2008 revision of GDAS

On July 23, 2008, Mike Cowlishaw published Draft 1.68 of GDAS [Cowlishaw GDAS changes]. Cowlishaw explicitly acknowledged that IEEE 754 had been approved in June 2008 and updated GDAS to reflect the new standard, including changes to exponent constraints, terminology, and arithmetic operations.

However, the same revision introduced a rounding direction absent from the newly approved standard:

> The rounding mode *round-05up* has been added. This permits arithmetic at shorter lengths to be carried out in a fixed-precision environment without double rounding.

This statement remains in the revision history of GDAS Version 1.70, dated March 25, 2009. While Cowlishaw was updating GDAS to conform to the newly approved IEEE standard, he simultaneously incorporated a rounding direction addressing a numerical limitation left unresolved by that standard.

### 6.2 Historical chronology

| Date | Event |
|---|---|
| August 31, 2004 | IBM files its original decimal rerounding patent application. |
| March 2, 2006 | Original IBM patent application becomes public. |
| March 1, 2007 | Claimed priority date of IBM's second round-for-reround patent family. |
| May 22, 2007 | GDAS test specification incorporates 05up rounding. |
| 2007 | IBM POWER6 decimal floating-point hardware supports rerounding. |
| June 2008 | IEEE 754-2008 approved without round05up. |
| July 23, 2008 | GDAS Draft 1.68 formally incorporates round-05up. |
| April 10, 2008 | IBM files a notice of appeal after final rejection of the original application. |
| January 23, 2009 | USPTO issues notice of abandonment for US20060047738A1. |
| March 25, 2009 | GDAS Version 1.70 published. |
| 2019 | IEEE 754-2019 retains the five existing rounding directions. |
| February 11, 2025 | IBM obtains another round-for-reround continuation patent. |

The chronology indicates that round05up was not a subsequent invention that IEEE 754-2008 could not reasonably have anticipated.

### 6.3 Existing implementations

Round05up is not a theoretical proposal. It is already available in hardware and in widely used software:

| Implementation | Name of the rounding direction |
|---|---|
| Power ISA 2.05 and later (from POWER6) | Round to Prepare for Shorter Precision |
| z/Architecture decimal floating-point facility | Round to prepare for shorter precision |
| decNumber library (also used within GCC's libdecnumber) | `DEC_ROUND_05UP` |
| Python `decimal` module | `ROUND_05UP` |
| Other GDAS-based libraries (e.g. Haskell `decimal-arithmetic`, Rust `fpdec`) | `Round05Up` |

Every implementation listed defines the rounding direction in the same way: round toward zero unless the last retained digit would be zero or five, in which case an inexact result is rounded away from zero. This existing practice supplies both a reference definition and evidence of demand [Power ISA; z/Architecture; Cowlishaw decNumber; Python decimal].

## 7. IBM Patent Portfolio

IBM has pursued patent protection for decimal round-for-reround technology for roughly two decades, through two distinct filings by the same inventors, Eric Schwarz and Martin Schmookler.

The original application, US20060047738A1 (filed 2004) [US 2006/0047738], describes a decimal rounding mode preserving information necessary for subsequent rounding. According to the USPTO file history for application 10/930,129, it received a non-final rejection in October 2007 and a final rejection in December 2007. IBM requested a pre-appeal brief conference and filed a notice of appeal in April 2008, but the application was abandoned, with the notice of abandonment issued on January 23, 2009. It did not issue as a patent.

A separate patent family, claiming priority from March 1, 2007, and directed toward decimal floating-point instructions executed in round-for-reround mode, has issued as the following chain of continuation patents, as recited in the description of US12223290B2 [US 12,223,290]:

| US patent | Date granted | Title |
|---|---|---|
| US8443029B2 [US 8,443,029] | May 14, 2013 | Round for reround mode in a decimal floating point instruction |
| US9201846B2 | December 1, 2015 | Same |
| US9690544B2 | June 27, 2017 | Same |
| US9851946B2 | December 26, 2017 | Same |
| US10127014B2 | November 13, 2018 | Same |
| US10423388B2 | September 24, 2019 | Same |
| US10782932B2 | September 22, 2020 | Same |
| US11698772B2 [US 11,698,772] | 2023 | Prepare for shorter precision (round for reround) mode in a decimal floating-point instruction |
| US12223290B2 | February 11, 2025 | Decimal floating-point instruction in a round-for-reround mode |

Google Patents lists an anticipated expiration of March 1, 2027, for US12223290B2, consistent with a twenty-year term from the 2007 priority date. That date is Google's estimate, not a legal determination.

The continuation of patent activity into 2025 is noteworthy for a technique developed before IEEE 754-2008, and it is relevant to standardization and to independent software implementations.

### 7.1 Relationship to IEEE standardization

The author has found no public record of whether licensing assurances concerning round-for-reround were submitted during the development of IEEE 754-2008, whether the rounding direction was formally proposed, or what role, if any, intellectual property considerations played. The existence of patents does not establish that they influenced standardization. Nor does publication of the algorithm in GDAS necessarily establish freedom to implement every technique described in the patent literature. The scope, enforceability, expiration, and licensing implications of individual claims require separate legal analysis.

## 8. Efficient Software Implementation

A correctly implemented rounding subsystem already determines whether discarded information is nonzero. Round05up therefore requires only a test for divisibility of the retained coefficient by five and a conditional increment.

### 8.1 Densely Packed Decimal

In a decimal digit-oriented representation such as Densely Packed Decimal (DPD), the least significant decimal digit can be examined through appropriate decoding logic. Incrementing a decimal digit from zero to one or five to six cannot propagate a carry into another decimal digit.

### 8.2 Binary-encoded coefficients

In binary coefficient representations, including Binary Integer Decimal (BID) and Unpacked Binary Decimal (UBD) [Miguel UBD], the least significant decimal digit is not directly accessible. However, modular arithmetic permits divisibility by five to be tested without division or a remainder instruction [Granlund & Montgomery 1994].

### 8.3 Divisibility testing using modular multiplicative inverses

Because five is relatively prime to 2⁶⁴, a multiplicative inverse I exists such that 5I ≡ 1 (mod 2⁶⁴).

```
I = 0xCCCCCCCCCCCCCCCD
T = 0x3333333333333333
```

T is the integer quotient of (2⁶⁴ − 1) divided by five.

```c
bool divisibleBy5(uint64_t n) {
    return n * UINT64_C(0xCCCCCCCCCCCCCCCD)
        <= UINT64_C(0x3333333333333333);
}
```

If n = 5q, then nI ≡ q (mod 2⁶⁴). The wrapping product is exactly n/5 and cannot exceed T. Conversely, if the wrapping product is no greater than T, multiplying it by five cannot overflow, and the original integer must be divisible by five.

This requires only one wrapping multiplication and one unsigned comparison.

### 8.4 Extension to 128-bit coefficients

The corresponding 128-bit constants are:

```
Inverse:   0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCD
Threshold: 0x33333333333333333333333333333333
```

However, a more efficient technique is available on 64-bit processors. Because 2⁶⁴ ≡ 1 (mod 5), a 128-bit integer C = H × 2⁶⁴ + L satisfies C ≡ H + L (mod 5).

The two limbs can be folded into a single 64-bit integer using addition with end-around carry. If addition overflows, the discarded 2⁶⁴ is equivalent to one modulo five. Adding the carry back preserves divisibility by five.

```c
bool divisibleBy5_128(uint64_t hi, uint64_t lo) {
    uint64_t sum = hi + lo;
    sum += (sum < lo);
    return sum * UINT64_C(0xCCCCCCCCCCCCCCCD)
        <= UINT64_C(0x3333333333333333);
}
```

On a conventional 64-bit processor supporting addition with carry, the essential computation consists of four operations:

| Operation | Purpose |
|---|---|
| ADD | Add the two 64-bit limbs |
| ADC | Incorporate the end-around carry |
| MUL | Multiply by the modular inverse |
| CMP | Determine divisibility by five |

The predicate can be evaluated without conditional branching, assuming suitable compiler code generation. A decimal128 coefficient requires at most 113 binary bits, so the technique applies to every valid decimal128 coefficient. The conceptual instruction count excludes constant loading and materialization of the comparison result.

### 8.5 Integration into rounding machinery

Conceptually:

```
case round05Up:
    increment = inexact && divisibleBy5(coefficient)
```

The additional rounding direction requires no new arithmetic representation or auxiliary floating-point status information. The ordinary finite-result rounding decision can be localized within the rounding subsystem, although exceptional conditions such as overflow must also be handled according to the specified semantics. GDAS specifies overflow behavior corresponding to rounding toward zero; decNumber's `DEC_ROUND_05UP`, for example, produces the same overflow result as `DEC_ROUND_DOWN` [Cowlishaw 2009; Cowlishaw decNumber].

The implementation cost appears small. Actual execution cost depends on compiler optimization, processor architecture, and the organization of the rounding subsystem.

## 9. The Binary Analogue: Round-to-Odd

Binary arithmetic has an analogous technique known as *round-to-odd*, also called *jamming*. An inexact intermediate binary result is truncated and its least significant retained bit is set to one [Boldo & Melquiond 2005].

For subsequent binary rounding to nearest, two additional bits of intermediate precision are generally required to distinguish exact boundaries from halfway boundaries. Decimal round05up achieves the corresponding objective with only one additional decimal digit because both zero and five can be excluded as terminal digits of inexact intermediate results.

| Property | Binary round-to-odd | Decimal round05up |
|---|---|---|
| Rerounding information preserved in numerical result | Yes | Yes |
| Separate sticky bit required afterward | No | No |
| Minimum extra precision for general rerounding | Two binary bits | One decimal digit |
| Included in IEEE 754-2019 | No | No |

Both techniques preserve the effect of discarded nonzero information within the numerical representation. A future IEEE 754 revision could consider standardizing this capability for both binary and decimal arithmetic.

## 10. The Puzzling Omission from IEEE 754

The exclusion of round05up from IEEE 754-2008 is difficult to reconcile with its mathematical utility, implementation simplicity, and demonstrated hardware feasibility. By the time the standard was approved, the technique had been developed, publicly documented, and implemented in commercial decimal floating-point hardware.

Nevertheless, round05up was not included, even as an optional rounding direction, although IBM's hardware already exposed the same mode. Within weeks of approval, Cowlishaw explicitly incorporated it into GDAS, citing its ability to support shorter-precision arithmetic without double rounding [Cowlishaw GDAS changes]. It has since become available in decNumber, Python's `decimal` module and other GDAS-based libraries (§6.3). IEEE 754-2019 nevertheless retained the same five rounding directions [IEEE 754-2019].

Several possible explanations merit investigation:

- The working group may have considered round05up too specialized.
- It may have wished to limit implementation requirements.
- Rounding for subsequent rerounding may have been considered outside the intended scope.
- Intellectual property considerations may have influenced the decision.
- The rounding direction may never have been formally proposed.

No documentary evidence has yet been established identifying the actual rationale.

The author welcomes historical documentation and recollections from participants in the IEEE 754-2008 standardization process. In particular, it would be valuable to establish whether round05up was formally proposed, considered and rejected, or never formally proposed at all. It would also be valuable to establish whether binary round-to-odd was considered.

Regardless of the historical explanation, the numerical limitation remains.

## 11. Recommendations

A future revision of IEEE 754 should consider standardizing round05up as an additional rounding direction for decimal floating-point arithmetic. The specification should address its mathematical definition, applicability across operations, rerounding guarantees, overflow and underflow, subnormal results, exception semantics, preferred exponents and quantum, correct rounding of elementary functions, and language-level accessibility.

The GDAS definition provides an established starting point. Standardization would facilitate consistent implementation across hardware architectures, programming languages, and software decimal floating-point libraries.

Of particular importance is the ability to perform arithmetic at native decimal128 precision and obtain correctly rounded results at shorter application-defined precisions and quantum exponents without exposing auxiliary floating-point state.

Consideration should also be given to standardizing binary round-to-odd. Even optional standardization would improve the current situation, in which implementations wishing to expose this capability must define their own extensions.

## 12. Conclusion

Round05up occupies a unique position among decimal rounding directions. Its purpose is not merely to select a nearby representable value according to an application preference. Its purpose is to preserve information necessary for a future rounding decision.

Conventional rounding discards information customarily maintained in a sticky bit. Round05up preserves the effect of that information within the numerical result itself, without increasing the size of the floating-point representation.

This enables arithmetic at native decimal floating-point precision followed by correctly rounded shorter-precision results, subject to the necessary representability conditions, without auxiliary numerical state.

The technique is applicable across arithmetic operations, independent of the underlying decimal floating-point representation, and inexpensive to implement. Its mathematical rationale has been publicly documented for more than two decades. It has been implemented in commercial processors and formally specified in GDAS since July 2008.

Yet it remains absent from IEEE 754.

As programming languages increasingly consider native support for decimal floating-point arithmetic, the importance of correct application-defined rounding becomes increasingly apparent. For financial applications, where the correct rounding of monetary amounts is essential, this capability is particularly important.

Round05up is not merely a sixth rounding preference. It is a fundamental mechanism for preserving numerical correctness across successive rounding operations. It deserves recognition as a standardized rounding direction in IEEE 754.

## References

[Boldo & Melquiond 2005] S. Boldo and G. Melquiond, "When Double Rounding Is Odd," in *Proc. IMACS World Congress*, 2005.

[Cowlishaw 2009] M. F. Cowlishaw, *General Decimal Arithmetic Specification*, version 1.70, IBM, 25 March 2009. Available: https://speleotrove.com/decimal/decarith.pdf

[Cowlishaw decNumber] M. F. Cowlishaw, *The decNumber C Library*. Available: https://speleotrove.com/decimal/decnumber.html

[Cowlishaw GDAS changes] M. F. Cowlishaw, *General Decimal Arithmetic Specification: Change History*. Available: https://speleotrove.com/decimal/dachange.html

[Cowlishaw decTest changes] M. F. Cowlishaw, *General Decimal Arithmetic Testcases: Change History*. Available: https://speleotrove.com/decimal/dtchange.html

[Eisen et al. 2007] L. Eisen, J. W. Ward III, H.-W. Tast, N. Mäding, J. Leenstra, S. M. Mueller, C. Jacobi, J. Preiss, E. M. Schwarz, and S. R. Carlough, "IBM POWER6 accelerators: VMX and DFU," *IBM Journal of Research and Development*, vol. 51, no. 6, pp. 663–684, 2007.

[Granlund & Montgomery 1994] T. Granlund and P. L. Montgomery, "Division by Invariant Integers Using Multiplication," in *Proc. ACM SIGPLAN Conference on Programming Language Design and Implementation (PLDI)*, 1994.

[IEEE 754-2008] IEEE, *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2008, Institute of Electrical and Electronics Engineers, August 2008.

[IEEE 754-2019] IEEE, *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2019 (revision of IEEE Std 754-2008), Institute of Electrical and Electronics Engineers, July 2019. DOI: 10.1109/IEEESTD.2019.8766229. Available: https://ieeexplore.ieee.org/document/8766229

[Miguel UBD] Miguel, *UBD: An Unpacked Binary Decimal Format for Fast Software Decoding of IEEE 754 decimal128*, Decimal128 whitepaper. Available: https://migueldecimal128.github.io/decimal128-www/whitepapers/ubd.html

[Power ISA] IBM, *Power ISA*, version 2.05 and later, Book I: Decimal Floating-Point Facility.

[Python decimal] Python Software Foundation, *decimal — Decimal fixed-point and floating-point arithmetic*. Available: https://docs.python.org/3/library/decimal.html

[US 2006/0047738] E. M. Schwarz and M. S. Schmookler (IBM), *Decimal rounding mode which preserves data information for further rounding to less precision*, US Patent Application Publication US 2006/0047738 A1, application 10/930,129, filed 31 August 2004, published 2 March 2006. Available: https://patents.google.com/patent/US20060047738A1/en. File history: https://data.uspto.gov/patent-file-wrapper/search/details/10930129/documents

[US 8,443,029] E. M. Schwarz and M. S. Schmookler (IBM), *Round for reround mode in a decimal floating point instruction*, US Patent 8,443,029 B2, 14 May 2013. Available: https://patents.google.com/patent/US8443029B2/en

[US 11,698,772] E. M. Schwarz and M. S. Schmookler (IBM), *Prepare for shorter precision (round for reround) mode in a decimal floating-point instruction*, US Patent 11,698,772 B2, 2023. Available: https://patents.google.com/patent/US11698772B2/en

[US 12,223,290] E. M. Schwarz and M. S. Schmookler (IBM), *Decimal floating-point instruction in a round-for-reround mode*, US Patent 12,223,290 B2, 11 February 2025. Its description recites the full continuation chain. Available: https://patents.google.com/patent/US12223290B2/en

[z/Architecture] IBM, *z/Architecture Principles of Operation*, chapter 20: Decimal-Floating-Point Instructions.

</div>
