---
layout: default
permalink: /whitepapers/round-unnecessary.html
title: "RoundUnnecessary: Selective Exactness Without Status Flags — Decimal128"
description: "RoundUnnecessary is a proposed rounding direction under which a decimal operation traps instead of returning an inexact result, letting developers require exactness operation by operation without floating-point status flags. This paper argues for its recognition in IEEE 754."
heading: "RoundUnnecessary (Selective Exactness Without Status Flags)"
---

<div class="whitepaper" markdown="1">

<div class="whitepaper-abstract" markdown="1">

**Abstract.** IEEE 754-2019 defines five rounding directions for decimal floating-point arithmetic. Each specifies how an exact mathematical result is mapped onto a representable value when rounding is necessary, but none lets a program require, through its choice of rounding direction, that a result be exact.

`RoundUnnecessary` lets a program select, operation by operation, where rounding is forbidden: under it, an operation either returns an exact result or traps.

IEEE 754 does provide an Inexact exception and an associated status flag. However, most modern programming languages offer no convenient or portable access to floating-point status flags, and a model built on sticky, mutable exception state is poorly aligned with modern processor architectures and concurrent programming models.

This paper proposes an additional rounding direction, `RoundUnnecessary`, at the programming-language level, under which an arithmetic operation traps when it would otherwise signal the IEEE 754 Inexact exception. The concept is established in Java through `RoundingMode.UNNECESSARY`, and related trap-on-inexact facilities exist in the General Decimal Arithmetic Specification and its implementations. Extending it to IEEE 754 decimal floating-point arithmetic would give developers a consistent, efficient, and portable means of enforcing exactness for the large classes of computations in which they can establish that rounding should never be necessary.

**Keywords:** decimal floating-point, IEEE 754, decimal128, rounding direction, Inexact exception, exactness, trap, alternate exception handling, GDAS.

</div>

---

## 1. Introduction

IEEE 754 defines five rounding directions for decimal floating-point arithmetic (IEEE 754-2019, 4.3):

- roundTiesToEven
- roundTiesToAway
- roundTowardZero
- roundTowardPositive
- roundTowardNegative

Each determines how an exact mathematical result is mapped onto a representable floating-point value, and implicit in the selection of any of them is permission to produce an inexact result when the exact result cannot be represented.

Some applications cannot accept an inexact result. In such applications, the developer may be able to establish, through careful consideration of the operations being performed and the permissible range of their operands, that the results should be exact. The proposed `RoundUnnecessary` rounding direction expresses this requirement explicitly. Unlike the conventional rounding directions, it does not specify how an inexact result should be rounded; instead, it prohibits the successful completion of an operation that would otherwise signal the Inexact exception.

The proposal is directed at programming-language support for floating-point arithmetic. It does not propose changes to processor instruction sets, hardware rounding controls, or floating-point status registers, but rather an extension of the rounding directions available to developers through programming-language constructs and floating-point arithmetic libraries. The means by which a rounding direction is supplied to an arithmetic operation is the subject of a companion whitepaper, *Rounding as a Receiver* [11], and is not addressed here.

### 1.1 Terminology

This paper distinguishes between the signaling of an IEEE 754 exception and the trapping of that exception. An *exception* is an exceptional numerical condition as defined by IEEE 754, and the term *signal* refers to the occurrence of that condition. A *trap* is an interruption of normal execution in response to such a condition. The mechanism by which a trap is implemented is programming-language-specific: it may involve throwing an exception, invoking a panic mechanism, or aborting execution.

IEEE 754 exceptions are referred to by the names used in clause 7 of the standard: Invalid Operation, Division by Zero, Overflow, Underflow, and Inexact.

The proposed rounding direction is written `RoundUnnecessary`, consistent with the companion paper's `Round05Up` (Section 12). Within the text of IEEE 754, which names rounding directions in lower camel case, it would be spelled `roundUnnecessary`.

## 2. The IEEE 754 Inexact Exception

IEEE 754 defines five floating-point exceptions: Invalid Operation, Division by Zero, Overflow, Underflow, and Inexact (IEEE 754-2019, clause 7). The Inexact exception is signaled when the rounded result differs from the exact mathematical result, subject to the semantics of the particular operation (7.6). Under default exception handling, the operation returns its rounded result and sets the corresponding status flag.

An application wishing to enforce exactness can, in principle, perform the following sequence:

1. Clear the Inexact status flag.
2. Perform the arithmetic operation.
3. Examine the Inexact status flag.
4. Take appropriate action if the flag has been set.

When IEEE 754-1985 was developed, the status-flag model was a reasonable architectural choice: floating-point arithmetic was viewed primarily in the context of sequential execution, with a processor maintaining accumulated exception state in a status register. Section 3 explains why this model fits modern processors, programming languages, and concurrent execution poorly. More fundamentally, it separates the detection of an exceptional numerical condition from its handling: an arithmetic operation produces a numerical result while modifying auxiliary state that the application must subsequently examine.

`RoundUnnecessary` removes this dependency. By selecting it, the developer expresses the expectation of exactness as a computational requirement. If the assumptions underlying the calculation are violated and an inexact result would otherwise be produced, the operation traps immediately rather than silently accepting an unexpected loss of numerical information. A mathematical expectation thereby becomes an enforceable numerical invariant, without the application maintaining or examining floating-point status flags.

## 3. Floating-Point Status Flags in Modern Programming Languages

Many processor architectures maintain hardware status registers containing flags corresponding to the IEEE 754 exceptions, for binary floating-point arithmetic and, on processors with decimal hardware, for decimal arithmetic as well. Sticky flags, which accumulate across operations, sit poorly with modern processor design: superscalar, out-of-order, and speculative execution across multiple execution units must track dependencies on them and manage state that the computation itself does not need. A per-instruction indicator that reports only on the most recent operation is a different matter; Section 9.6 shows how a hardware implementation of `RoundUnnecessary` can use one.

Nor does the existence of status registers imply that programming languages provide practical access to them. Most modern languages abstract floating-point operations from the underlying processor, and access to status flags is unavailable, implementation-dependent, or confined to platform-specific interfaces. C is the principal exception: `<fenv.h>` provides portable functions for testing and clearing exception flags, and C23 extends the floating-point environment to decimal floating-point types. In practice, however, reliable use of these functions depends on the `FENV_ACCESS` pragma, which major compilers have historically supported incompletely or not at all, so that optimization may reorder or eliminate the flag accesses on which the application depends.

The limitation is particularly relevant to decimal floating-point arithmetic. Native hardware support for IEEE 754 decimal arithmetic is largely confined to IBM's POWER and Z processor architectures, which represent a relatively small portion of the processor market. On the dominant architectures, x86-64 and ARM64, decimal128 arithmetic must be implemented in software. Maintaining decimal status flags therefore requires an explicit software mechanism for managing mutable exception state, with attendant implementation complexity and computational overhead, particularly in concurrent programming environments. `RoundUnnecessary` avoids the need for such a mechanism when the developer requires an exact result.

### 3.1 Accumulated exception state

IEEE 754 status flags are sticky: once set, a flag remains set until explicitly cleared. Consequently, the Inexact flag does not necessarily identify the operation that produced an inexact result. An application that wishes to associate Inexact with an individual operation must manage the flag carefully, and clearing it may destroy information that another component of the application expects to remain available. Status flags thereby introduce dependencies between otherwise independent computational operations.

### 3.2 Concurrency and execution environments

Modern programming languages make extensive use of threads, tasks, coroutines, and asynchronous execution. Although hardware status registers are generally maintained separately for each hardware thread, this does not necessarily correspond to the execution-context semantics of the language: a lightweight task may execute on different operating-system threads during its lifetime, and multiple independent tasks may execute in turn on the same thread.

A software decimal implementation must therefore decide whether exception state is associated with a thread, a task, an explicit computational context, or some other abstraction. These considerations introduce complexity unrelated to the arithmetic itself. `RoundUnnecessary` avoids them by communicating the exactness requirement directly to the arithmetic operation.

### 3.3 Performance considerations

Clearing and examining status flags around individual operations introduces additional work, and maintaining software status flags may require accessing and modifying memory that would not otherwise be involved in the computation. The rounding machinery, by contrast, already determines whether an operation produces an inexact result. Requiring the application to recover this information through a separate status mechanism is unnecessary when its intention can be communicated directly to the operation.

### 3.4 Programming clarity

The requirement that an operation produce an exact result is a property of that operation. Expressing it through the selected rounding direction is more explicit than manipulating and subsequently examining auxiliary floating-point state: the developer declares the requirement where the computation is performed, and the operation becomes self-contained with respect to its enforcement.

## 4. The Proposed RoundUnnecessary Rounding Direction

**An arithmetic operation performed using RoundUnnecessary shall trap when it would otherwise signal the IEEE 754 Inexact exception.**

For an operation producing a valid numerical result, the result shall be returned normally if it can be represented exactly within the applicable destination format and operation-specific constraints. If producing the result would require inexact rounding, the operation shall trap. Whatever trap mechanism the programming language employs, the operation shall not return successfully with an inexact numerical result. The selection of `RoundUnnecessary` thus constitutes an assertion by the developer that no numerical information should be lost.

Other IEEE 754 exceptions, such as Invalid Operation and Division by Zero, retain their independent semantics under the present proposal. The possibility of extending `RoundUnnecessary` to trap on these conditions is discussed in Section 11.7.

### 4.1 Exact results

Consider a monetary amount that must be represented using two digits to the right of the decimal point.

| Exact value | Required quantum | Result |
|---:|---:|---|
| 123.45 | 0.01 | 123.45 |
| 123.4500 | 0.01 | 123.45 |
| 123.4 | 0.01 | 123.40 |
| 123.00 | 0.01 | 123.00 |
| 123.451 | 0.01 | Trap |
| 123.459 | 0.01 | Trap |

Removing trailing zeros does not lose numerical information, so `RoundUnnecessary` permits it, along with other exact changes to the representation of a value. The requirement is numerical exactness, not preservation of the original coefficient or quantum exponent.

### 4.2 Exactness versus representational changes

The name `RoundUnnecessary` should not be read as prohibiting all use of the rounding machinery. An operation may adjust its coefficient and quantum exponent while preserving its numerical value exactly. Converting 123.4500 to 123.45, for example, removes two digits from the coefficient, but because both are zero, no numerical information is lost.

Such an operation is permitted under `RoundUnnecessary`. The determining condition is whether the operation would signal Inexact, not whether digits were discarded or the representation was modified.

## 5. Precedent

Trapping on inexact decimal results is an established capability. Existing systems differ, however, in where the exactness requirement resides.

### 5.1 Java

Java provides a rounding mode named `UNNECESSARY` through the `java.math.RoundingMode` enumeration [4]. When it is selected, an operation that would require inexact rounding throws an `ArithmeticException`, which in the terminology of this paper is Java's trap mechanism.

```java
BigDecimal amount = new BigDecimal("123.4500");
amount.setScale(2, RoundingMode.UNNECESSARY);
```

The operation succeeds and returns 123.45. In contrast:

```java
BigDecimal amount = new BigDecimal("123.451");
amount.setScale(2, RoundingMode.UNNECESSARY);
```

throws an `ArithmeticException`. Java also permits `UNNECESSARY` within a `MathContext`, applying the exactness requirement to arithmetic performed at a prescribed precision:

```java
MathContext mc =
    new MathContext(34, RoundingMode.UNNECESSARY);

BigDecimal result = new BigDecimal("1")
    .divide(new BigDecimal("3"), mc);
```

Because one-third has no finite decimal representation, the operation traps by throwing an `ArithmeticException`.

Java's `BigDecimal` is an arbitrary-precision type rather than an IEEE 754 format, but its treatment of exactness carries over directly.

### 5.2 The General Decimal Arithmetic Specification and decNumber

The General Decimal Arithmetic Specification [7], on which IEEE 754 decimal arithmetic was substantially based, defines a context containing, for each exceptional condition, a status flag and a trap-enabler. When a condition occurs whose trap-enabler is set, it is reported through an implementation-defined trap rather than by default handling.

The specification defines Inexact alongside a separate Rounded condition, which is raised whenever digits are discarded, including when every discarded digit is zero. This is the distinction drawn in Section 4.2: trapping Inexact, not Rounded, expresses a requirement for numerical exactness.

IBM's decNumber library [9], an implementation of the specification, records conditions in the status field of its context structure and raises `SIGFPE` when the corresponding bit in the context's traps field is set.

### 5.3 Python

Python's `decimal` module [10] implements the specification. Each context carries a table of trap-enablers and a table of flags keyed by condition. Enabling the trap for Inexact causes any operation that would discard nonzero digits to raise `decimal.Inexact`, a subclass of `ArithmeticError`, without returning a result:

```python
ctx = Context(prec=34, traps=[Inexact, InvalidOperation, DivisionByZero, Overflow])
Decimal("123.4500").quantize(Decimal("0.01"), context=ctx)  # 123.45
Decimal("123.451").quantize(Decimal("0.01"), context=ctx)   # raises Inexact
```

The corresponding status flag is set even when the trap is taken.

### 5.4 Assessment

These precedents establish that trapping on inexact decimal results is well understood and practical. In the General Decimal Arithmetic Specification and its implementations, the trap is a property of a mutable context, enabled or disabled independently of the rounding direction. Python's realization of that context reflects an execution model in which Python code has historically executed one thread at a time, and does not carry over directly to languages in which lightweight tasks execute in parallel and migrate between operating-system threads. There, a mutable trap table shared across computations reintroduces the dependencies described in Section 3.

Java instead embeds the requirement in the rounding mode supplied with the operation, so that the exactness requirement travels with the operation itself, alongside the developer's choice of how any other result is to be rounded. This is the model adopted here. The proposal extends it to IEEE 754 decimal floating-point arithmetic, including decimal128.

## 6. Relationship to IEEE 754 Alternate Exception Handling

IEEE 754-2008 introduced, and IEEE 754-2019 retains, alternate exception handling (clause 8). Language standards should define means by which a program can associate alternate exception-handling attributes with a block of code. Among these are immediate attributes, under which the signaling of a specified exception interrupts execution of the associated block as soon as possible. Applied to Inexact, immediate alternate exception handling yields behavior closely resembling the trap proposed here.

The two are therefore compatible: an operation performed under `RoundUnnecessary` behaves as though Inexact were subject to immediate, non-resuming alternate exception handling scoped to that operation alone. `RoundUnnecessary` is nevertheless the better means of expressing exactness, for four reasons.

*Adoption.* Clause 8 is a recommendation, and in the years since its introduction it has seen little adoption in mainstream programming languages. A requirement expressed through the rounding direction can be supported by any decimal arithmetic library that already accepts a rounding direction, without new language syntax or compiler support.

*Granularity.* Alternate exception handling is associated with blocks. A single financial computation routinely combines operations that must be exact, such as summing monetary amounts, with operations whose rounding is explicitly authorized, such as computing interest. Expressing this through block attributes requires nesting or partitioning the computation by exception policy. Expressing it through the rounding direction attaches the requirement to each operation, where the developer already decides how that operation's result may be rounded.

*Coherence of intent.* Whether an operation may round, and how, is a single decision. Under clause 8, the developer selects a rounding direction that authorizes rounding and separately establishes a handler that forbids it. `RoundUnnecessary` states the requirement once, as the rounding direction.

*Implementation.* In a software implementation, immediate alternate exception handling requires a mechanism for locating and transferring control to the handler in effect for the current block. `RoundUnnecessary` requires only an additional case in the rounding machinery (Section 9.2). Hardware offers an immediate form of its own: the Power ISA lets a program enable an exception for Inexact in the floating-point status and control register and select a processor mode in which an enabled exception invokes a system handler [12, Book I, 4.4]. That trap, however, applies to binary as well as decimal operations, and the mode belongs to the thread and the operating system, so it cannot be scoped to a single operation as `RoundUnnecessary` is.

## 7. Applicability Across Computational Operations

`RoundUnnecessary` is not limited to quantization or conversion. It applies to every operation for which IEEE 754 specifies the signaling of Inexact.

| Operation | Example | Outcome |
|---|---|---|
| Addition | 12.34 + 5.66 | 18.00 |
| Subtraction | 12.34 − 2.34 | 10.00 |
| Multiplication | 12.50 × 0.20 | 2.50 |
| Division | 10.00 ÷ 4 | 2.50 |
| Division | 10.00 ÷ 3 | Trap |
| Square root | √6.25 | 2.50 |
| Square root | √2 | Trap |
| Exponentiation | pown(1.50, 2) | 2.25 |
| Exponentiation | pown(1.01, 100) | Trap |
| Compound interest | compound(0.05, 2) | 1.1025 |
| Compound interest | compound(0.05, 100) | Trap |
| Fused multiply-add | FMA(2.50, 2, 0.25) | 5.25 |
| Quantization to cents | 12.3400 | 12.34 |
| Quantization to cents | 12.345 | Trap |
| Round to integral (exact) | roundToIntegralExact(12.00) | 12 |
| Round to integral (exact) | roundToIntegralExact(12.50) | Trap |
| Conversion from character sequence | "123.45" | 123.45 |
| Conversion from character sequence | "1.000000000000000000000000000000000001" (37 digits) | Trap |

Several results in this table are shown with two digits to the right of the decimal point for illustration; the operations themselves do not necessarily impose that quantum.

### 7.1 Arithmetic at native floating-point precision

Decimal128 provides 34 decimal digits of significand precision. Although sufficient for many financial and commercial calculations, this does not guarantee exact results. Division frequently produces a nonterminating expansion, multiplication may produce a coefficient requiring more than 34 digits, and exponentiation (`pown`) and compound interest (`compound`) (IEEE 754-2019, 9.2) can rapidly produce exact results requiring far more.

In contrast, addition and subtraction in typical financial applications can generally be expected to produce exact results, as can multiplication by quantities and by simple percentages. A developer can therefore identify large classes of financial calculations for which rounding should never be necessary, select `RoundUnnecessary` for them, and immediately detect violations of the underlying assumptions, while explicitly authorizing rounding in a specified direction for operations such as division, exponentiation, and compound interest, where rounding may be unavoidable.

### 7.2 Quantization

Quantization is a particularly important application. Financial applications frequently require monetary amounts to be expressed with two digits to the right of the decimal point, and may need to distinguish an amount that has already been properly rounded from one that still requires rounding.

IEEE 754 specifies that `quantize` (IEEE 754-2019, 5.3.2) signals Inexact when the resulting value differs from the original as a consequence of rounding. `RoundUnnecessary` therefore requires no operation-specific semantics for quantization: the operation traps whenever it would otherwise signal Inexact.

| Operand | Target quantum exponent | Result using roundTiesToEven | Inexact signaled |
|---:|---:|---:|---|
| 123.4500 | −2 | 123.45 | No |
| 123.451 | −2 | 123.45 | Yes |
| 123.456 | −2 | 123.46 | Yes |
| 123.4 | −2 | 123.40 | No |

An accounting system receiving 123.456, for example, may be required to reject the amount rather than silently round it to 123.46, leaving responsibility for rounding with the component that performed the original calculation.

Two further properties of `quantize` are relevant. It does not signal Underflow, even when the result is both subnormal and inexact. And if the coefficient required to represent the result at the specified quantum exponent exceeds the precision of the destination format, it signals Invalid Operation, which under the present proposal retains its independent semantics.

### 7.3 Fused multiply-add

The exactness requirement applies to the result of the fused operation, not to its internal multiplication. An implementation may require an intermediate product that cannot be represented in decimal128; nevertheless, if the exact combined result is representable, the operation must succeed under `RoundUnnecessary`. Internal steps must not independently trigger a trap merely because intermediate values exceed the destination precision. The requirement concerns the externally observable mathematical operation, and the same principle applies to `pown`, `compound`, and other operations involving multiple internal steps.

### 7.4 Elementary functions

The same principle applies to square roots, exponentiation, logarithms, exponential functions, and other elementary functions, which produce exact results for some operands and irrational or otherwise nonrepresentable results for others. An implementation supporting `RoundUnnecessary` must distinguish these cases correctly, which may require operation-specific exactness tests: the absence of discarded nonzero digits in a finite internal approximation does not by itself establish that the exact result is representable.

## 8. Financial and Commercial Applications

Financial applications frequently require results to be rounded in accordance with applicable laws, regulations, and contractual obligations; interest and tax calculations, for example, may have to be rounded to the cent using prescribed rules. Such applications must distinguish two fundamentally different computational intentions:

- Performing a calculation for which rounding is explicitly authorized in accordance with a specified rounding direction.
- Performing a calculation for which any loss of numerical information constitutes an error.

Conventional rounding directions address the first; `RoundUnnecessary` addresses the second. A well-designed financial application should distinguish the two rather than indiscriminately authorize rounding throughout its arithmetic.

### 8.1 Preventing unauthorized rounding

Consider an accounting system that receives a monetary amount from an external application responsible for calculating and properly rounding it. The accounting system should not silently perform additional rounding. If the amount contains nonzero digits beyond the cent, this may indicate a programming error, a failure to apply the required rounding rules, or a violation of an interface contract. Selecting `RoundUnnecessary` when quantizing the amount to cents ensures that such a condition traps immediately.

### 8.2 Verification of numerical invariants

Certain operations are expected to produce exact results because of properties established elsewhere in the application. Examples include:

- Addition and subtraction of monetary amounts within established numerical ranges.
- Multiplication by quantities and simple percentages within established numerical ranges.
- Converting monetary amounts into integer numbers of cents.
- Performing unit conversions expected to be exact.
- Applying exact scaling factors.
- Converting numerical values between representations.
- Performing divisions where divisibility has been established.
- Validating the precision of imported financial data.

In these circumstances, `RoundUnnecessary` provides an executable assertion of a numerical invariant: the developer's reasoning about the operation and its operands becomes an enforceable runtime contract. If the invariant is violated through inexactness, the operation traps rather than returning a plausible but unexpectedly rounded result.

### 8.3 Detection of programming errors

Silent rounding can conceal programming errors. A calculation expected to be exact may produce an inexact result because of an incorrect operand, an unexpected quantum exponent, or a defect in the calculation itself, and under a conventional rounding direction it continues without any indication that an assumption has been violated. `RoundUnnecessary` makes this loss of information immediately detectable, which is particularly valuable in financial software, where numerical errors may propagate through many subsequent calculations before becoming apparent.

## 9. Implementation in Decimal Floating-Point Arithmetic

A particularly attractive property of `RoundUnnecessary` is its implementation simplicity. A correctly implemented IEEE 754 decimal rounding subsystem must already determine whether the result of an operation is exact, so implementing `RoundUnnecessary` does not ordinarily require additional numerical computation.

### 9.1 The sticky bit

During conventional rounding, information about the discarded portion of the significand is customarily maintained in a *sticky bit*, which records whether any discarded bit or decimal digit beyond the explicitly retained rounding digits is nonzero. Its meaning is the same in binary and decimal arithmetic, independent of the significand encoding. Together with any retained rounding digits, it establishes whether truncation would be exact. For `RoundUnnecessary`, the distinction among less than, exactly, and greater than halfway is immaterial; the only question is whether the discarded portion is zero.

### 9.2 Integration into existing rounding machinery

The implementation can be expressed conceptually as:

```
case RoundUnnecessary:
    if inexact:
        trapInexact()
    increment = false
```

If the result is exact, no rounding increment is necessary; if it is inexact, the trap mechanism is invoked. The operation need not return an additional status value, expose a floating-point status register, or maintain auxiliary exception state. The exactness requirement is visible to the application through the rounding direction alone; a hardware implementation may still consult a per-instruction indicator internally (Section 9.6).

The function `trapInexact()` is deliberately programming-language-independent; its implementation is determined by the mechanisms available in the language. It must not return normally to the rounding machinery.

### 9.3 Placement of the trap mechanism

The trap mechanism should be invoked directly within the rounding machinery, at the point where inexactness of the final result is established. It should not be necessary to propagate an inexact-result indication through multiple layers of the implementation, nor to propagate original operands, operation identifiers, or diagnostic information through the rounding subsystem solely to support a trap.

The trap mechanism should use the information already available where inexactness is detected. Depending on the implementation, this may include:

- The sign of the result.
- The retained coefficient.
- The quantum exponent.
- Available information concerning the discarded portion.

The precise diagnostic interface is an implementation decision.

### 9.4 Installable trap handlers

An implementation may permit applications to install a trap handler invoked when `RoundUnnecessary` detects an inexact result, for application-specific diagnostics, logging, or translation into a programming-language-specific exception. The handler should receive diagnostic information already available within the rounding machinery, and must not permit the operation to resume with an inexact result. If the handler returns normally, the implementation must still invoke its default trapping or termination mechanism. This preserves the fundamental contract of `RoundUnnecessary`: an inexact result must never be returned as a successful result.

### 9.5 The exact-result fast path

In a properly designed decimal implementation, the rounding direction need only be examined when the result would otherwise be inexact. Operations producing exactly representable results bypass rounding-direction dispatch entirely, provided they have no other rounding-direction-dependent semantics, such as the sign of an exact zero from cancellation. This matters in financial applications, where addition and subtraction of monetary amounts and multiplication by quantities and simple percentages routinely produce exact results within the precision and exponent range of decimal128.

Consequently, introducing `RoundUnnecessary`, including support for installable trap handlers, imposes no additional overhead on an exact-result fast path that bypasses rounding-direction dispatch. The trap path can be a cold path, taken only when `RoundUnnecessary` is selected and the operation would otherwise signal Inexact. No additional floating-point representation or status flag is required.

On processors that implement decimal arithmetic in hardware the argument differs. The hardware does not divert exact results past a rounding-direction dispatch; it reports inexactness only after the instruction has completed. An implementation must therefore examine that report, or compare the result with the operand, after every operation performed under `RoundUnnecessary`, whether exact or not. Operations under the other rounding directions remain unaffected.

The broader design and performance implications of rounding-direction-independent fast paths will be addressed in a separate whitepaper.

### 9.6 Hardware decimal floating point

On a processor that implements decimal floating-point arithmetic in hardware, `RoundUnnecessary` cannot be a hardware rounding direction, and need not be. The Power ISA, implemented by the POWER processors, illustrates both points [12].

*No room for a hardware direction.* The Power ISA selects the decimal rounding direction with a 3-bit field, and all eight of its encodings are assigned: the five IEEE 754 directions, round away from zero, round to nearest with ties toward zero, and round to prepare for shorter precision, the hardware form of `Round05Up` [12, Book I, Figure 76]. A hardware `RoundUnnecessary` would require a wider field. Defining it at the programming-language level (Section 1) avoids this.

*A per-instruction indicator.* The Power ISA's Fraction Inexact bit is set when "the last Arithmetic or Rounding and Conversion instruction either produced an inexact result during rounding or caused a disabled Overflow Exception", and "this bit is not sticky" [12, Book I, 4.2.2]. It is cleared when a disabled Invalid Operation or Zero Divide exception occurs [12, Book I, 5.5.10.1–5.5.10.2]. These are exactly the conditions under which Sections 4 and 11 require a trap, and under which they do not. Because the indicator describes only the most recent instruction, the objection of Section 3.1 to accumulated state does not apply to it.

An implementation can therefore realize `RoundUnnecessary` in either of two ways:

- For arithmetic, perform the operation in any rounding direction and examine the indicator immediately afterwards. The rounding direction does not matter: an exact result is the same in every direction, and an inexact one is never returned.
- For quantization, rounding to an integral value, and conversion to a narrower format, compare the result with the operand. Apart from an invalid operation, these operations change the value only when they are inexact, so a comparison detects inexactness without reading any status. The NaN that an invalid operation returns compares unordered, and does not trap (Section 11.4).

One instruction needs care. The Power ISA's round-to-integral instruction "without inexact" does not recognize an inexact exception condition [12, Book I, 5.5.10.5], and it sets the indicator to zero. An implementation of roundToIntegralExact under `RoundUnnecessary` must use the "with inexact" form, or the comparison.

The cost of the check is paid by every operation performed under `RoundUnnecessary`, exact or not (Section 9.5). The other rounding directions do not pay it.

z/Architecture, the other processor family with decimal hardware named in Section 3, is expected to allow the same approach. Its specifics are not examined here.

## 10. Programming-Language Trap Mechanisms

Programming languages differ in their mechanisms for interrupting normal execution: some provide conventional exceptions, others panic mechanisms or explicit process termination. The semantics of `RoundUnnecessary` do not require a particular model; they require only that an operation producing an inexact result trap rather than return successfully with a rounded value.

The following table illustrates possible default trap mechanisms in several languages.

| Programming language | Possible trap mechanism |
|---|---|
| C | `abort()` or an application-installed nonreturning handler |
| Swift | `fatalError()` |
| Java | `ArithmeticException` |
| Kotlin | `ArithmeticException` |
| Rust | `panic!()` |
| Zig | `@panic()` |
| Go | `panic()` |
| C# | `ArithmeticException` |

Kotlin and C# do not provide IEEE 754 decimal types natively; their entries illustrate the mechanism a decimal library in those languages would naturally use.

These mechanisms are not identical. Some permit handling or recovery at a higher level of execution; others normally terminate the process. The mechanism should be selected according to the conventions of the language and the requirements of the implementation. What matters is that the operation cannot return an inexact result as though the exactness requirement had been satisfied.

## 11. Interaction with IEEE 754 Exceptions

`RoundUnnecessary` is defined specifically in terms of the Inexact exception. It does not cause a trap solely because another IEEE 754 exception has been signaled.

### 11.1 Overflow

When the exact finite result exceeds the representable range of the destination format, it cannot be returned exactly. Under default exception handling, Overflow is accompanied by Inexact (IEEE 754-2019, 7.4), so such an operation must trap under `RoundUnnecessary`; an infinity or maximum finite value must not be returned in place of the exact finite result. Implementations must ensure that overflow paths invoke the trap mechanism even when they bypass the ordinary rounding machinery. The trap is required because the operation would otherwise signal Inexact, not because Overflow is independently designated as a trapping condition.

### 11.2 Underflow and subnormal results

A subnormal result is not necessarily inexact. If the exact result is representable as a subnormal decimal128 value, the operation must succeed under `RoundUnnecessary`, subject to any independent exceptional conditions; if it is too small to be represented exactly, the operation must trap. The determining condition is the signaling of Inexact, not the classification of the result as normal or subnormal (7.5).

### 11.3 Division by Zero

Division by Zero is a distinct IEEE 754 exception (7.3). Under the present proposal, selecting `RoundUnnecessary` does not by itself alter its specified handling; any associated trap remains governed by the implementation's existing exception-handling semantics.

### 11.4 Invalid Operation

Invalid Operation is similarly distinct from Inexact (7.2). Operations such as the square root of a negative finite number, zero divided by zero, or infinity multiplied by zero are governed by the invalid-operation rules, and `RoundUnnecessary` does not cause a trap solely because Invalid Operation has been signaled.

### 11.5 NaNs and infinities

The propagation of NaNs and the handling of infinities continue to follow the applicable IEEE 754 rules. The presence of a special value does not by itself establish that inexact rounding has occurred: propagating a quiet NaN or adding a finite value to infinity does not ordinarily signal Inexact, and so would not trap solely because `RoundUnnecessary` was selected.

### 11.6 Status flags

In an environment that supports status flags, `RoundUnnecessary` need not eliminate or replace them; the implementation may continue to maintain exception status information in accordance with its exception-handling semantics. The defining property of `RoundUnnecessary` is that the application need not examine the Inexact flag to enforce its exactness requirement.

### 11.7 Consideration of additional trapping conditions

There is a reasonable argument that selecting `RoundUnnecessary` should also cause a trap when an operation signals Invalid Operation or Division by Zero. A developer who has reasoned that an operation should be exact may also have established that it should be mathematically valid and free of division by zero, so either condition could represent a violation of the underlying assumptions.

However, such an extension would fundamentally broaden the semantics: `RoundUnnecessary` would no longer simply be a rounding direction but an exception-handling policy governing conditions unrelated to rounding. It would also raise questions about quiet NaN propagation and mathematically valid operations involving infinities. If the developer's intention is to require an exact finite result, a propagated quiet NaN or an infinite result may be equally unacceptable, even though neither necessarily signals an exception. The question then becomes whether the developer is expressing a requirement about rounding or about the validity and classification of the result.

Although these considerations merit further discussion, this paper does not recommend extending `RoundUnnecessary` beyond trapping on operations that would otherwise signal Inexact. Maintaining this distinction preserves the conceptual integrity of the rounding-direction attribute and avoids coupling it with a more general exception-handling policy.

## 12. Relationship to Round05Up

In a companion paper, *Round05Up: The Missing Rounding Direction in IEEE 754 Decimal Floating-Point Arithmetic* [8], the author proposes standardizing the rounding direction known in the General Decimal Arithmetic Specification as round-05up.

Although `Round05Up` and `RoundUnnecessary` address different requirements, both provide capabilities that would otherwise require additional mechanisms for communicating or preserving rounding information. `Round05Up` preserves the information necessary for correct subsequent rounding within the numerical result itself; `RoundUnnecessary` converts the detection of an inexact result into an immediate trap.

| Property | Round05Up | RoundUnnecessary |
|---|---|---|
| Primary objective | Correct subsequent rounding | Enforcement of exactness |
| Inexact numerical result permitted | Yes | No |
| Separate status flag required by application | No | No |
| Additional numerical representation required | No | No |
| Implementable within rounding machinery | Yes | Yes (in hardware, by a per-instruction inexact indicator; Section 9.6) |
| Included in IEEE 754-2019 | No | No |
| Established precedent | GDAS and IBM hardware | Java; GDAS trap-enablers |

Together, these rounding directions address two limitations of conventional rounding interfaces, letting applications express computational intentions directly through the selection of a rounding direction, without access to auxiliary floating-point state.

## 13. Recommendations

A future revision of IEEE 754 should consider recognizing `RoundUnnecessary` as an additional rounding direction at the programming-language level, or as an equivalent standardized per-operation exactness requirement. The specification should establish that:

- An operation that would otherwise signal Inexact shall trap.
- Exact numerical results are returned normally, subject to the independent semantics of other IEEE 754 exceptions.
- Discarding trailing zeros does not constitute inexact rounding.
- Exact subnormal results are permitted.
- Overflow of an exact finite result shall trap because it would otherwise signal Inexact.
- Other IEEE 754 exceptions retain their independent semantics.
- Internal computational steps do not independently trigger traps when the final mathematical result is exact.
- Programming languages may implement traps using their native exception, panic, or termination mechanisms.
- Applications need not maintain or examine floating-point status flags to enforce exactness.
- No new hardware rounding-direction encoding is required: implementations with hardware decimal arithmetic can realize `RoundUnnecessary` with an existing per-instruction inexact indicator, or by comparing results with operands (Section 9.6).

The precise trap mechanism should remain compatible with the programming-language execution environment. Extension to Invalid Operation and Division by Zero is not part of this recommendation (Section 11.7).

Recognition within IEEE 754 would establish consistent semantics across programming-language constructs and floating-point arithmetic libraries, without requiring changes to processor instruction sets or native hardware support.

Although this paper focuses on decimal floating-point arithmetic, the underlying requirement also arises in binary arithmetic, for example in integer-valued computations performed in binary formats. Its applicability there is narrower, because typical decimal fractions such as 0.10 are not representable in binary, and is left to future work.

## 14. Conclusion

IEEE 754 detects inexact arithmetic through a status flag, a model that modern programming languages expose poorly and that fits modern processors and concurrent execution poorly. `RoundUnnecessary` lets a developer state, as the rounding direction of an operation, that the operation must be exact, and causes it to trap rather than silently return a rounded result. The capability has precedent in Java and in the General Decimal Arithmetic Specification, applies across arithmetic operations, and can be implemented within existing rounding machinery without overhead on the exact-result fast path. It gives financial and commercial applications a direct way to distinguish calculations for which rounding is authorized from those for which any loss of numerical information is an error, and it deserves recognition in IEEE 754 at the programming-language level.

## References

[1] IEEE. *IEEE Standard for Binary Floating-Point Arithmetic*. IEEE Std 754-1985.

[2] IEEE. *IEEE Standard for Floating-Point Arithmetic*. IEEE Std 754-2008.

[3] IEEE. *IEEE Standard for Floating-Point Arithmetic*. IEEE Std 754-2019. Cited clauses: 4.3 (rounding-direction attributes), 5.3.1 (roundToIntegralExact), 5.3.2 (quantize), 5.4.2 (conversion from decimal character sequences), 7.2–7.6 (exceptions), 8 (alternate exception handling), 9.2 (pown, compound).

[4] Oracle. *Java Platform API Specification — java.math.RoundingMode*.
https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/RoundingMode.html

[5] Oracle. *Java Platform API Specification — java.math.BigDecimal*.
https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/BigDecimal.html

[6] Oracle. *Java Platform API Specification — java.math.MathContext*.
https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/math/MathContext.html

[7] Cowlishaw, M. F. *General Decimal Arithmetic Specification*, Version 1.70.
https://speleotrove.com/decimal/decarith.pdf

[8] Miguel. *Round05Up: The Missing Rounding Direction in IEEE 754 Decimal Floating-Point Arithmetic*. Decimal128 whitepaper.
https://migueldecimal128.github.io/decimal128-www/whitepapers/round05up.html

[9] Cowlishaw, M. F. *The decNumber C Library*.
https://speleotrove.com/decimal/decnumber.html

[10] Python Software Foundation. *decimal — Decimal fixed-point and floating-point arithmetic*.
https://docs.python.org/3/library/decimal.html

[11] Miguel. *Rounding as a Receiver: Explicit Rounding Control for Decimal Arithmetic in Concurrent Programs*. Decimal128 whitepaper.
https://migueldecimal128.github.io/decimal128-www/whitepapers/rounding-receiver.html

[12] IBM. *Power ISA*, Version 2.07 B. April 9, 2015. Cited: Book I, 4.2.2 (Floating-Point Status and Control Register), 4.4 (floating-point exceptions and the FE0 and FE1 modes), 5.5.10 (DFP exceptions), Figure 76 (DFP rounding-mode control).

</div>
