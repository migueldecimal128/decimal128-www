---
layout: default
permalink: /whitepapers/decimal-representations.html
title: "No One Right Answer: Interchange and In-Memory Encodings of IEEE 754 Decimal Floating Point — Decimal128"
description: "DPD, BID, XPD, XBD and UBD encode exactly the same IEEE 754 decimal values. This paper explains why each exists, why none is best everywhere, and why an in-memory representation should not be fixed to an interchange encoding."
heading: "No One Right Answer (Interchange and In-Memory Encodings of IEEE 754 Decimal Floating Point)"
---

<div class="whitepaper" markdown="1">

## One value, five encodings

DPD, BID, XPD, XBD and UBD encode exactly the same information. No one format is *better* than the others; each serves a purpose. Converting from one format to another is a lossless transformation: every value, including its sign, quantum and NaN payload, survives. (A non-canonical BID or DPD bit pattern comes out canonical, with the same value; see *Canonical at the boundary*.)

What differs is the cost. A transformation may be quite inexpensive, or relatively expensive. It is important to fully understand these transformations for a decimal floating point architecture that will operate on multiple hardware platforms and/or multiple programming languages. Because we will generally be using all of the formats, we want to be selective, purposeful and thoughtful about which format to use in which context, in order to reduce unnecessary transformations. At the same time, for simplicity of code generation, we may choose to leave some transformations in place and let the optimizer unwind the unnecessary ones.

## Encodings

* **DPD** (Densely Packed Decimal): an IEEE 754-2019 decimal interchange encoding, implemented in hardware by IBM (POWER and IBM Z).
* **BID** (Binary Integer Decimal): the other IEEE 754-2019 decimal interchange encoding, proposed by Intel and not implemented in any hardware.
* **XPD** (XOR Packed Decimal): the DPD encoding XORed with the DPD encoding of +0E+0, so that all bits clear is the zero value +0E+0.
* **XBD** (XOR Binary Decimal): the same for BID, so that all bits clear is +0E+0.
* **UBD** (Unpacked Binary Decimal): an unpacked binary layout for decimal128, in which all bits clear is also +0E+0.

Each abbreviation names a scheme, independent of width. When the width matters it is always written: DPD32, DPD64 and DPD128 for decimal32, decimal64 and decimal128 in DPD, and likewise BID128, XBD64, UBD128 and so on.

## Interchange and in-memory formats

Programs written in high-level languages never see the in-memory representation of decimal values: the compiler and runtime hide it. However programs must confront representation at the boundary. Because IEEE 754-2019 defines both DPD and BID as *interchange formats*, programs *must* choose one every time they serialize or deserialize.

Behind that boundary, the in-memory format is chosen per architecture: XPD128 on ppc64le, and UBD128 elsewhere. That is unlike float64, where the compiler emits CPU-specific instructions but the bits are the same everywhere.

## Why the in-memory formats exist

If there were one standard format supported by all processors (as there is with binary64) there would be no decision to make. Even if it were not supported by all processors, a single format would leave no decision to make.

With decimal floating point we have two things that work against us. First, IEEE 754-2019 defines two different interchange encodings, DPD and BID, that cannot be distinguished by looking at the bits. Second, only one CPU manufacturer, IBM (POWER and IBM Z), implements decimal floating point in hardware today, and those CPUs are a tiny fraction of the CPUs in use. (Fujitsu's SPARC64 also implemented DPD in hardware but is no longer in production.) Even with two different encodings, if Intel had implemented decimal floating point in hardware we would not be having this discussion. Instead, the vast majority of users are forced to run software implementations of decimal floating point.

That has a cost. Most software implementations of decimal floating point have a reputation for poor performance. In the general case computing decimal floating point is expensive ([Benchmark Matrix](https://migueldecimal128.github.io/decimal128-www/whitepapers/benchmark-matrix.html)). This was the motivation for UBD, a decimal128 format that is faster and shorter to decode on general-purpose processors ([UBD](https://migueldecimal128.github.io/decimal128-www/whitepapers/ubd.html)).

A second problem with the IEEE 754 decimal interchange formats involves adverse interactions between the representations of zero and initialized/cleared memory. 

For binary floating point, all-zero-bits in the exponent with all-zero-bits in the significand equates to the value +0. This works well for our friends `float` and `double` (binary32 and binary64) where cleared memory generates zero. 

Another take, trying to address the same issue of cleared memory, was proposed by Cowlishaw et al. in ["A Decimal Floating-Point Specification"](https://www.speleotrove.com/mfc/files/cowlishaw2001-decimal-specification.pdf) [2001] where "It is also suggested that the minimum exponent value (0) be reserved as an indication of an uninitialized number." (last sentence Section 9)

Unfortunately, the decimal interchange formats were not designed for optimal cleared-memory behavior. All-zero-bits in the exponent corresponds to the minimum finite exponent for the width. All-zero-bits in the coefficient does correspond to zero in both DPD and BID. So the end result is that cleared memory represents *a* value of the zero cohort, but *not the most desirable* member of the zero cohort. 

| DPD & BID | All bits zero |
|---|---|
| decimal32 | +0E-101 |
| decimal64 | +0E-398 |
| decimal128 | +0E-6176 |

Support for unnormalized values, which preserve the quantum, is fundamental to the design of decimal floating point. When working with financial data, the *preferred exponent* generally works out automagically. 

However, it does *not* work well if you start off with the minimum possible exponent. The preferred exponent of an addition is the smaller of the operands' exponents (clause 5.4.1), so adding 1.25 to such a zero shows the difference. +0E+0 + 1.25 is 1.25, but +0E-6176 + 1.25 is 1.250000000000000000000000000000000 (34 digits, exponent −33). The two results are equal in value but differ in quantum, and they print differently, leading normal human beings to scratch their head and say `Huh?`.

C23 (clause 6.7.11, paragraph 11) applies *default initialization* to an object with static or thread storage duration that is not explicitly initialized, and to any object given an empty initializer `{}`. For a `_Decimal32`, `_Decimal64` or `_Decimal128`, default initialization guarantees positive zero but leaves the quantum exponent as implementation-defined: the object "is initialized to positive zero, and the quantum exponent is implementation-defined." Footnote 165 adds: "A representation with all bits zero results in a decimal floating-point zero with the most negative exponent." In practice this means that default-initialized variables are zero with the minimum exponent. 

Microsoft released .NET 11 on 10 Nov 2026, including `System.Numerics.Decimal128`, and it shows this in practice. `Decimal128` stores BID128 in memory, so `default(Decimal128)` and every element of a new array are all zero bits, which .NET prints as `0E-6176`. Starting a running total from `default`, the most common way to write one, gives 34-digit results (.NET 11 GA, runtime 11.0.0):

```csharp
Decimal128 sum = default;          // 0E-6176
sum += Decimal128.Parse("1.25");
sum += Decimal128.Parse("2.50");
Console.WriteLine(sum);            // 3.750000000000000000000000000000000
```

Starting instead from `Decimal128.Parse("0")`, which is +0E+0, gives `3.75`. 

Some might state that this behavior is desirable because it shows the user that they used an uninitialized variable, but that would be *trying to make a silk purse out of a sow's ear.*

This unfortunate design choice is the motivation behind XPD and XBD. With them, all zero bits is the member of the zero cohort with the expected exponent, +0E+0, instead of +0E-6176.

## The cost of conversion

Each conversion is built from four steps:

* **X**: XOR with the encoding of +0E+0. For decimal128 the low word of that encoding is zero, so this is one XOR on the high word. Trivial.
* **C**: check for non-canonical patterns and replace them with the canonical encoding of the same value. Needed only when the source is DPD or BID, which come from outside; the in-memory formats are always canonical (see *Canonical at the boundary*). Cheap.
* **P**: decode or encode the BID fields: test the leading combination bits for specials and the second significand form, extract the biased exponent and remove the bias. Cheap. UBD exposes the coefficient with one mask and the signed exponent with one arithmetic shift, so a conversion that ends at or starts from UBD instead of BID skips this step. That makes DPD → UBD very slightly less expensive than DPD → BID.
* **R**: decode the DPD declets into a binary coefficient, or encode a binary coefficient as DPD declets. Expensive. Decoding uses shifts, table lookups and multiplications. Encoding uses division by powers of 1000, so it costs more.

| From \ To | DPD | BID | XPD | XBD | UBD |
|---|---|---|---|---|---|
| **DPD** | — | C + R + P | C + X | C + R + P + X | C + R |
| **BID** | C + P + R | — | C + P + R + X | C + X | C + P |
| **XPD** | X | X + R + P | — | X + R + P + X | X + R |
| **XBD** | X + P + R | X | X + P + R + X | — | X + P |
| **UBD** | R | P | R + X | P + X | — |

* *(stub)* Measured costs per conversion, per width, on arm64, amd64 and ppc64le.

## Canonical at the boundary

A few bit patterns fall outside the range of values. IEEE 754-2019 lets both interchange encodings hold non-canonical bit patterns: in DPD, the 24 non-canonical declets (Table 3.3); in BID, a significand above the format's maximum, which is read as zero; and in both, non-zero bits in the coefficient of an infinity or a non-canonical NaN payload (clause 3.5.2). Each has a value defined by the standard. Computational operations must accept non-canonical operands and produce canonical results, but the quiet operations of clause 5.5 (copy, negate, abs, copySign) may propagate a non-canonical pattern.

Our rules are tighter than the standard's. BID and DPD bit patterns come from external sources, so we must accept non-canonical BID and DPD on input. Our in-memory formats are different: a non-canonical UBD, XBD or XPD pattern is never allowed, and encountering one would be a non-recoverable implementation error.

We can enforce this because every value from an external source in BID or DPD must be transformed into an in-memory format. That transformation includes checks for non-canonical significands that are subsequently mapped in accordance with IEEE 754-2019. As a result, any value in in-memory format is guaranteed canonical. The transformations that canonicalize are in only a few places, the conversions from BID and from DPD into an in-memory format, so they are easy to verify. Everything else either produces values from scratch, as parsing and arithmetic do, or converts between in-memory formats, canonical in and canonical out.

Separate functions report whether an external BID or DPD bit pattern is canonical before it is transformed. Internally, the IEEE 754-2019 `isCanonical` predicate simply returns true. Clause 5.7.2 allows this: implementations should extend isCanonical to formats that are not interchange formats "in ways appropriate to those formats, which might, or might not, have finite numbers, infinities, or NaNs that are non-canonical."

The result simplifies transformation and computation on the in-memory formats: no conversion, software kernel or quiet operation needs to check for non-canonical patterns.

## Examples by CPU

### IBM POWER (ppc64le)

POWER has hardware decimal floating-point instructions that work on DPD, which we want to utilize. Go stores decimals on POWER as XPD: all bits clear gives Go's zero value +0E+0, and a single XOR converts to and from the native DPD the hardware executes. A decimal operation that is a single POWER instruction is therefore straightforward: XPD → DPD → hardware → DPD → XPD. We expect/hope that repeated XOR ops with the same constant will be recognized by the optimizer so that repeated double XOR ops, tail of one op followed by head of another, will be optimized away. 

### IBM Z (s390x)

After ppc64le we will move on to using the CPU instructions on IBM Z (s390x), which has DPD in hardware but is big-endian. Today the Go port stores decimal64 as XBD64 and decimal128 as UBD128 on s390x and does all decimal arithmetic in software.

### CPUs without decimal hardware (arm64, amd64)

arm64 and amd64 have no decimal floating-point instructions, so all decimal arithmetic is done in software. Go stores decimal64 as XBD64 and decimal128 as UBD128 on these CPUs. In both, all bits clear is +0E+0, and UBD is laid out for fast decoding in software.

## Keep the in-memory format opaque

* Declaring that the in-memory representation is an interchange encoding gives up every choice above: XPD to drive DPD hardware with a single XOR, XBD and XPD so that all zero bits is +0E+0, and UBD for fast decoding in software.
* .NET made that declaration. When asked to keep the in-memory representation opaque, Microsoft replied that an alternate in-memory representation "is a non-starter. It breaks these being used as correct interchange formats, which is required for a runtime like this" ([dotnet/runtime#81376](https://github.com/dotnet/runtime/issues/81376#issuecomment-5023145817)).
* Interchange does not require it. BID and DPD are both interchange encodings, and IEEE 754-2019 favors neither. A program reading decimal data must know which encoding it is reading, and the re-encoding operations of clause 5.5.2 (encodeDecimal, decodeDecimal, encodeBinary, decodeBinary) exist for exactly that. If every input and output goes through an explicit encode or decode step, the in-memory representation is a black box.
* Microsoft's stronger argument is the platform ABI: "We are explicitly a runtime exposing an ABI primitive type which happens to be backed by a software based implementation. The x64 and Arm64 ABIs both explicitly require BID encoding and so the **only** legal format for the raw bytes of `Decimal32/64/128` for these official types is the BID encoding" ([dotnet/runtime#81376](https://github.com/dotnet/runtime/issues/81376#issuecomment-5024122509)). The x86-64 System V psABI and the Arm AAPCS64 do specify BID for `_Decimal32`, `_Decimal64` and `_Decimal128`.
* The ABI governs how a value crosses into native code: parameters, return values and the layout of structures shared with C. That is a boundary, like the interchange boundary, and values crossing it should be marshaled to BID, as interop marshaling already does for other types. .NET does not marshal there: it keeps BID in memory so that the bytes cross the boundary unchanged.
* Microsoft's own position elsewhere in the same discussion is that reading the raw bits "isn't supported and is classified as something that leads to non-reproducible results by the spec" ([dotnet/runtime#81376](https://github.com/dotnet/runtime/issues/81376#issuecomment-5087323439)). If the raw bits are not a supported way to observe a value, then BID in memory serves native interop, not interchange.
* The ABI is itself per platform. GCC represents the C decimal types as BID on x86 and x86-64 and as DPD on POWER and IBM Z, as quoted in the same discussion ([dotnet/runtime#81376](https://github.com/dotnet/runtime/issues/81376#issuecomment-1864898382)). Even by the ABI argument there is no one right answer.
* The cost of the declaration is visible: `default(Decimal128)` is +0E-6176, and a running total started from it prints 34 digits (see *Why the in-memory formats exist*).

## Sibling functions and naming

* Having several in-memory formats brings subtle complications that are only now becoming clear.
* We need internal *sibling* functions that behave identically but operate on different formats (DPD/BID/UBD/XBD/XPD), to avoid long chains of format conversions. Today an operation without a hardware instruction runs XPD128 → BID128 → UBD128 → software kernel → UBD128 → BID128 → XPD128.
* We need a naming convention for these siblings; without one, the code will be too hard for humans to follow.

</div>
