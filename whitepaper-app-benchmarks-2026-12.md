---
layout: default
permalink: /whitepapers/app-benchmarks-2026-12.html
title: "Application Benchmarks, December 2026 — Decimal128"
description: "Seven decimal applications timed on Apple M3 Pro and Intel i7-8650U: decimal128-c and decimal128-go against Intel libbid, decimal128-c-libbid, decNumber and Go's built-in decimal128."
heading: "Application Benchmarks (December 2026)"
---

<div class="whitepaper" markdown="1">

*Results of 2026-12-19 to 2026-12-21.*

<div class="whitepaper-abstract" markdown="1">

**Abstract.** Seven applications that compute with decimal numbers (banking, currency conversion, mortgage amortization, stock risk, tax returns, taxi fares and the Telco billing benchmark) were run with every decimal implementation available to them, on two machines: an Apple M3 Pro (arm64) and an Intel Core i7-8650U (x86_64). Every implementation's output was checked against a golden transcript. In C, decimal128-c is faster than Intel's libbid on every application on every machine, by a geometric mean of 3.57× on the M3 Pro and 2.74× on the i7-8650U, and faster than decNumber by 4.76× and 4.42×. decimal128-c-libbid, a drop-in replacement for libbid, sits between the two: decimal128-c is 1.54× and 1.28× faster. decimal128-c-bid, which runs decimal128-c's algorithms on values stored in libbid's BID128 encoding, is 1.09× and 1.09× slower than decimal128-c. In Go, the experimental built-in decimal128 type (math/decimal) is faster than decimal128-go on both workloads that have it.

</div>

---

## 1. What was measured

### 1.1 Applications

| Application | Workload | Correctness check |
|---|---|---|
| **banking** | 643 records: deposits, mortgages and credit cards | byte-identical to the decNumber transcript (3,326 lines) |
| **euro_conversion** | 100 records: legacy-currency ↔ euro triangulation | byte-identical to the decNumber transcript |
| **mortgagemath** | 100,000 loans from the 2025 HMDA originations: payment and full amortization schedule per loan | report byte-identical to the golden |
| **risk_management** | 20 stocks: per-stock CAPM prediction | number of the 20 outputs that are correctly rounded |
| **tax_preparation** | one return each for IRS 1040 (fed), California (ca) and North Carolina (nc) | value transcript against the decNumber golden |
| **taxi_trips** | one month of NYC yellow taxi trips (3.5 million): totals and a report by pickup zone and payment type | report byte-identical to the golden |
| **telco** | Cowlishaw's Telco billing benchmark, 1,000,000 calls | control totals 1004737.58 / 57628.30 / 25042.17, byte for byte |

### 1.2 Machines

| Machine | Architecture | OS | Compiler (C) | Go | How it ran |
|---|---|---|---|---|---|
| **Apple M3 Pro** | arm64 | macOS 26.6 | Apple clang 21.0 | go1.26.4 | all eight languages, one run |
| **Intel Core i7-8650U** | x86_64 | Linux 7.0 | GCC 15.2 | go1.26.8 | C and Go, pinned to one CPU |

### 1.3 Implementations

| Name | What it is | Version |
|---|---|---|
| **decimal128-c** | Miguel's decimal128 library in C | 7ef7bf2 |
| **decimal128-c-synth** | decimal128-c built without the compiler's 128-bit integer type, with 128-bit products made from 64-bit halves | 7ef7bf2 |
| **decimal128-c-libbid** | Intel libbid's API and results, with Miguel's algorithms | 1fbd4d1 |
| **decimal128-c-bid** | decimal128-c's API and algorithms with values stored in IEEE 754 BID128 encoding instead of decimal128-c's unpacked format (§2.1) | d1dc7e1 |
| **decimal128-go**, **-csharp**, **-java**, **-kotlin**, **-swift**, **-zig**, **-rust** | the same library ported to each language | Go f172276, C# 0b85bb9, Java aa087b4, Kotlin bc61c75, Swift 583e333, Zig 050beba, Rust da424d0 |
| **libbid** | Intel Decimal Floating-Point Math Library | 2.0 Update 4 |
| **decnumber** | IBM decNumber, decQuad module | 3.68 |
| **math/decimal** | Go's experimental built-in decimal128 type (`GOEXPERIMENT=decimal`) | go-decimal 882c30baa0 |
| **BigDecimal**, **System.Decimal** | Java/Kotlin and C# standard decimal types | JDK 21.0.11, .NET 10.0.16 |

### 1.4 Method

The figure reported is **compute**: nanoseconds per record for the application's arithmetic loop, after the input is loaded and before output is written, excluding process start-up. Each implementation runs in three separate processes; the figure is the fastest sample of all of them. On the JVM and CLR the loop is warmed first. On the M3 Pro, every implementation in every language ran in one interleaved run, except decimal128-swift, which was rerun later the same day after a fix to the Swift benchmark harnesses: they had called the library through unspecialized generic code and built a `String` for every value they printed, so they measured mostly harness overhead; decimal128-swift itself was also fixed to write every value straight into the output buffer, as decimal128-c does, rather than build a `String` and copy it. The C risk_management figures, on both machines and for every C implementation, also come from a later rerun the same day: the C harness's decimal128-c build had rescaled each value by converting the exponent to an integer and building the quantum with scaleB before every quantize, three library calls where libbid's build and every other language quantize to a stored 0.01 or 0.0001; it now does the same. mortgagemath and taxi_trips gained Swift, C#, Java, Kotlin, Zig and Rust versions the same evening, and were rerun on the M3 Pro in every language except math/decimal, whose figures are from the earlier run. Every port was then rerun on all of its applications after taking decimal128-c's short formatting path and its table-driven digit and exponent writers (decimal128-go with Go 1.27.5); decimal128-swift's banking and mortgagemath were rerun once more on an idle machine. decimal128-zig was then rerun on all three of its applications after a fix that gives its add, subtract, multiply, quantize, divide and compare decimal128-c's calling structure. On the i7-8650U, the C implementations ran in one interleaved run and the Go implementations in a second run. A ratio in this report is the other implementation's time divided by the decimal128 port's, so **a ratio above 1× means the decimal128 port is faster**, except in §3, where the ratio is math/decimal ÷ decimal128-go.

On 2026-12-20 every application was rerun on the M3 Pro in every language except math/decimal, whose figures are from the earlier run, after three changes. First, the ports' benchmark harnesses were brought closer to the C harnesses: where the C harness writes each value's digits into a byte buffer, the Go, C#, Java, Kotlin and Swift harnesses now do the same instead of building a `String` for every value. The string-building versions are kept and timed alongside as **decimal128-*lang*, string output** (§4.1). Second, the C# harnesses warm the loop for 500 ms before timing it, as the JVM harnesses already warm theirs; before, much of the C# tax_preparation time was the .NET runtime's unoptimized first tier. Third, tax_preparation's arrays of tax-form lines were sized to the lines each form uses: the UW-Madison C code declared 1,000 entries and zeroed all of them for every return inside the timed loop, a 16 KB memset that made up a third (nc) to nearly half (ca) of decimal128-c's time per return; it also read the clock for every return, for a date it never prints. Every language now declares and zeroes the same number of entries (fed 77, ca 49, nc 48), and the clock is read only when the date is printed. The i7-8650U tax_preparation figures come from the earlier code, which zeroed all 1,000 entries. Later the same day, decimal128-zig and decimal128-rust gained banking, euro_conversion, risk_management and tax_preparation, and decimal128-rust telco, each translated from the C harness; they and the C tax_preparation arms were run on the M3 Pro after the others.

tax_preparation computes one return per form, so its compute figures come from short samples and are the least stable in the report. On the JVM, the tax_preparation harnesses run the same passes untimed for two seconds before timing them: with one return per pass, the timed passes alone ended before the JIT compiler had optimized the fed form, and decimal128-java measured about 13,000 ns on fed instead of about 2,500. Java and Kotlin tax_preparation were rerun with that warm-up the same day; a five-second warm-up gives the same figures. On 2026-12-21, the Swift and Go tax_preparation harnesses stopped building the "Processing *n* tax return" progress line on every timed return, which they had done with the write switched off; the C harness prints it only in the checked pass, as the other ports do. Swift and Go tax_preparation were rerun on the M3 Pro. The same day, decimal128-java and decimal128-kotlin were rebuilt with their development checks off and every Java and Kotlin application rerun. The checks are switched by a constant in those ports' source, which had been left on, while the C and Swift ports, like every other figure in this report, are built without them. Alternating the two builds, the checks cost Java about 2% on risk_management and nothing measurable on euro_conversion. The machine was measurably slower that day than the day before, so some Java and Kotlin figures are a few percent higher than before.

## 2. C: decimal128-c against the other C implementations

Time relative to decimal128-c on the same machine (above 1× means decimal128-c is faster).

#### Apple M3 Pro

| App | decimal128-c ns/rec | decimal128-c-libbid | libbid | decnumber |
|---|--:|--:|--:|--:|
| banking | 543.5 | 1.14× | 1.97× | 2.78× |
| euro_conversion | 270.3 | 2.14× | 2.90× | 2.49× |
| mortgagemath | 9,374.6 | 1.22× | 3.33× | 6.67× |
| risk_management | 3,068.8 | 1.45× | 5.01× (15/20 †) | 17.38× |
| tax ca | 244.5 | 1.65× | 3.14× | 2.87× |
| tax fed | 1,394.1 | 1.59× | 2.44× | 3.12× |
| tax nc | 364.7 | 1.76× | 3.64× | 2.79× |
| taxi_trips | 71.3 | 1.48× | 5.49× | 8.85× |
| telco | 17.2 | 1.72× | 6.62× | 7.29× |
| **geomean** | | **1.55×** | **3.58×** | **4.78×** |

#### Intel i7-8650U

| App | decimal128-c ns/rec | decimal128-c-libbid | libbid | decnumber |
|---|--:|--:|--:|--:|
| banking | 1,066.4 | 1.16× | 2.17× | 3.86× |
| euro_conversion | 1,203.2 | 1.44× | 2.01× | 1.89× |
| mortgagemath | 18,150.6 | 1.43× | 4.32× | 8.32× |
| risk_management | 11,920.5 | 1.10× | 3.01× (15/20 †) | 11.64× |
| tax ca | 905.7 | 1.34× | 2.06× | 3.24× |
| tax fed | 6,375.9 | 1.08× | 1.58× | 2.27× |
| tax nc | 1,736.4 | 1.03× | 1.74× | 2.81× |
| taxi_trips | 188.4 | 1.59× | 4.94× | 8.02× |
| telco | 46.2 | 1.47× | 5.45× | 5.51× |
| **geomean** | | **1.28×** | **2.74×** | **4.42×** |

† libbid is faithfully rounded on risk_management but not correctly rounded: it is 1 ULP high on the 5 hardest-tie predictions, so 15 of 20 outputs are correct and it fails the check. Its time is shown for comparison.

On the i7-8650U, decimal128-c-libbid comes closest to decimal128-c on tax nc (1.03×) and tax fed (1.08×).

### 2.1 decimal128-c-bid

decimal128-c-bid is decimal128-c with its values stored in the IEEE 754 BID128 encoding, the binary-integer-significand encoding Intel's libbid uses, instead of decimal128-c's own unpacked format. The API and the algorithms are the same, so this measures the cost of the storage format alone.

These figures come from separate runs that alternated the two, decimal128-c then decimal128-c-bid, twice, each from source with the same application code. Each figure is the median of the two rounds' fastest samples, and both rounds agree to within 3% on every row. Ratios above 1× mean decimal128-c is faster.

| App | M3 Pro decimal128-c | M3 Pro decimal128-c-bid | ratio | i7-8650U decimal128-c | i7-8650U decimal128-c-bid | ratio |
|---|--:|--:|--:|--:|--:|--:|
| banking | 543.7 | 558.8 | 1.03× | 1,070.2 | 1,129.0 | 1.05× |
| euro_conversion | 271.1 | 285.3 | 1.05× | 1,201.7 | 1,232.9 | 1.03× |
| mortgagemath | 9,335.8 | 10,164.4 | 1.09× | 18,144.0 | 21,131.4 | 1.16× |
| risk_management | 3,079.2 | 3,427.1 | 1.11× | 11,893.0 | 12,637.4 | 1.06× |
| tax ca | 373.7 | 374.5 | 1.00× | 904.9 | 972.8 | 1.08× |
| tax fed | 1,773.8 | 1,819.1 | 1.03× | 6,269.6 | 6,741.5 | 1.08× |
| tax nc | 490.9 | 630.7 | 1.28× | 1,745.4 | 1,860.1 | 1.07× |
| taxi_trips | 68.8 | 81.9 | 1.19× | 188.4 | 214.7 | 1.14× |
| telco | 16.7 | 18.1 | 1.08× | 46.1 | 51.1 | 1.11× |
| **geomean** | | | **1.09×** | | | **1.09×** |

The decimal128-c figures here differ from the ones above, which come from another run; these tax_preparation figures predate the change to its line arrays (§1.4).

## 3. Go: decimal128-go against math/decimal

Go's built-in decimal128 is in two of the applications. Time in ns per record; the ratio is math/decimal ÷ decimal128-go, so **below 1× means math/decimal is faster**. The two Go arms are built by different Go toolchains (§1.2 and §1.3).

| App | Apple M3 Pro decimal128-go | Apple M3 Pro math/decimal | ratio | Intel i7-8650U decimal128-go | Intel i7-8650U math/decimal | ratio |
|---|--:|--:|--:|--:|--:|--:|
| mortgagemath | 10,851.3 | 8,412.4 | 0.78× | 21,423.7 | 15,656.5 | 0.73× |
| taxi_trips | 121.7 | 80.6 | 0.66× | 305.9 | 219.0 | 0.72× |

## 4. Across languages (Apple M3 Pro)

Compute time of each language's port (decimal128-c, decimal128-go, and so on), ns per record. Every language runs every application.

On banking, decimal128-zig and decimal128-rust are about 40% faster than decimal128-c, though the work they do apart from text is about the same as C's. The C harness keeps UW-Madison's text handling: it builds messages with `sprintf` and transcript lines with a printf-style formatter, so a format string is parsed at run time on every call, which is about 260 of decimal128-c's 544 ns per record. Zig and Rust resolve their formatting when compiling. Go's `fmt.Sprintf` also parses at run time; C#, Java, Kotlin and Swift compile their string interpolation into appends but build a new string for each message.

| App | c | go | swift | csharp | java | kotlin | zig | rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| banking | 543.5 | 623.8 | 560.1 | 527.2 | 689.0 | 670.7 | 328.2 | 325.9 |
| euro_conversion | 270.3 | 316.9 | 270.0 | 394.0 | 408.2 | 432.6 | 275.0 | 283.5 |
| mortgagemath | 9,374.6 | 10,851.3 | 9,851.2 | 15,234.8 | 17,241.3 | 19,815.7 | 9,353.6 | 8,995.1 |
| risk_management | 3,068.8 | 4,068.8 | 3,614.6 | 4,495.8 | 5,841.7 | 6,000.0 | 2,800.0 | 2,889.6 |
| tax ca | 244.5 | 331.3 | 234.3 | 302.8 | 467.7 | 558.2 | 219.9 | 230.8 |
| tax fed | 1,394.1 | 1,741.4 | 1,269.2 | 2,080.8 | 2,679.8 | 2,611.8 | 1,230.2 | 1,476.1 |
| tax nc | 364.7 | 472.4 | 380.1 | 523.2 | 546.1 | 542.8 | 392.7 | 383.6 |
| taxi_trips | 71.3 | 121.7 | 86.2 | 115.9 | 184.7 | 217.8 | 66.3 | 71.3 |
| telco | 17.2 | 25.1 | 26.4 | 34.3 | 38.4 | 39.9 | 15.8 | 15.7 |

Each language's own decimal type, relative to that language's decimal128 port (above 1× means the port is faster): Java BigDecimal is 2.72×–7.15× slower on the seven workloads it runs; on telco, Kotlin's BigDecimal is 3.34× slower and C#'s System.Decimal 2.95× slower. Swift Foundation's Decimal is 108.7× slower on telco. Foundation's Decimal is not an IEEE 754 decimal type: it drops trailing zeros, storing 57628.30 as 57628.3, so it cannot remember that an amount has two decimal places. Its telco harness therefore tells the formatter that amounts are in cents, and the formatter pads the zeros back, as a Swift program formatting money with Decimal would; the decimal128 ports need no such help, because their values keep their quantum. Foundation's figure includes that padding.

### 4.1 Values written into a buffer, or through strings

How much of each figure is output: each port's time when the harness writes values' digits into a byte buffer, as the C harnesses do (the figures above), and when it builds a `String` for each value instead (**string output**), ns per record. Only applications whose output handling changed have both.

| App | go | swift | csharp | java | kotlin |
|---|--:|--:|--:|--:|--:|
| banking | – | 560.1 → 1,124.2 (2.01×) | – | – | – |
| euro_conversion | 316.9 → 546.5 (1.72×) | 270.0 → 770.2 (2.85×) | 394.0 → 542.3 (1.38×) | 408.2 → 627.5 (1.54×) | 432.6 → 821.7 (1.90×) |
| risk_management | 4,068.8 → 4,358.4 (1.07×) | – | – | 5,841.7 → 6,108.4 (1.05×) | 6,000.0 → 6,237.5 (1.04×) |
| tax ca | – | – | 302.8 → 329.0 (1.09×) | 467.7 → 462.5 (0.99×) | 558.2 → 608.2 (1.09×) |
| tax fed | – | – | 2,080.8 → 2,286.1 (1.10×) | 2,679.8 → 2,925.2 (1.09×) | 2,611.8 → 2,873.8 (1.10×) |
| tax nc | – | – | 523.2 → 563.8 (1.08×) | 546.1 → 617.8 (1.13×) | 542.8 → 664.5 (1.22×) |
| telco | 25.1 → 32.8 (1.31×) | – | 34.3 → 41.6 (1.21×) | 38.4 → 47.8 (1.24×) | 39.9 → 49.2 (1.23×) |

## Appendix: every result

Each table is one application on one machine, fastest first. **p10–p90** is the spread of the second half of the samples; a wide range means the figure is not stable. **correct**: ✓ = byte-exact against the golden; *n*/20 = correctly rounded outputs (risk_management); † = faithful-rounding near-miss. ⚠ = the runner's external clock disagrees with the harness's own clock.

#### banking — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| rust | decimal128-rust | **325.9** | 327.2–361.0 | ✓ | da424d0 |
| zig | decimal128-zig | 328.2 | 330.2–362.3 | ✓ | 050beba |
| csharp | decimal128-csharp | 527.2 | 536.0–1,051.4 | ✓ | 0b85bb9 |
| c | decimal128-c | 543.5 | 548.9–589.7 | ✓ | 7ef7bf2 |
| swift | decimal128-swift | 560.1 | 562.6–608.4 | ✓ | 583e333 |
| c | decimal128-c-libbid | 619.0 | 622.5–670.6 | ✓ | 1fbd4d1 |
| go | decimal128-go | 623.8 | 628.5–811.6 | ✓ | f172276 |
| kotlin | decimal128-kotlin | 670.7 | 753.7–1,093.8 | ✓ | bc61c75 |
| java | decimal128-java | 689.0 | 766.8–1,302.1 | ✓ | aa087b4 |
| c | libbid | 1,072.4 | 1,074.1–1,160.6 | ✓ | Intel-RDFP-20U4 |
| swift | decimal128-swift, string output | 1,124.2 | 1,203.3–1,217.1 | ✓ | 583e333 |
| c | decnumber | 1,513.5 | 1,545.2–1,636.0 | ✓ | decNumber-3.68 |
| java | bigdecimal | 2,962.9 | 3,030.5–4,070.5 | ✓ | BigDecimal-JDK21.0.11 |

> c libbid: `POWER(1+r, −n)` maps to libbid's general `bid128_pow` (computed in binary128); decimal128-c uses the integer-exponent `d128_compound`, decNumber `decNumberPower`. libbid has no integer-exponent power. The string re-layout is ≈2% here.

#### banking — Intel i7-8650U

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| c | decimal128-c | **1,066.4** | 1,071.6–1,091.6 | ✓ | 7ef7bf2 |
| c | decimal128-c-libbid | 1,233.1 | 1,240.2–1,252.7 | ✓ | 1fbd4d1 |
| go | decimal128-go | 1,856.0 | 1,870.2–2,672.5 | ✓ | 33250f5 |
| c | libbid | 2,317.8 | 2,324.5–2,342.3 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 4,119.7 | 4,131.6–4,150.6 | ✓ | decNumber-3.68 |

> c libbid: `POWER(1+r, −n)` maps to libbid's general `bid128_pow` (computed in binary128); decimal128-c uses the integer-exponent `d128_compound`, decNumber `decNumberPower`. libbid has no integer-exponent power. The string re-layout is ≈2% here.

#### euro_conversion — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| swift | decimal128-swift | **270.0** | 291.2–294.2 | ✓ | 583e333 |
| c | decimal128-c | 270.3 | 290.7–297.0 | ✓ | 7ef7bf2 |
| zig | decimal128-zig | 275.0 | 277.0–303.1 | ✓ | 050beba |
| rust | decimal128-rust | 283.5 | 311.1–319.1 | ✓ | da424d0 |
| go | decimal128-go | 316.9 | 340.9–348.1 | ✓ | f172276 |
| csharp | decimal128-csharp | 394.0 | 395.7–399.4 | ✓ | 0b85bb9 |
| java | decimal128-java | 408.2 | 459.4–554.3 | ✓ | aa087b4 |
| kotlin | decimal128-kotlin | 432.6 | 495.1–588.5 | ✓ | bc61c75 |
| csharp | decimal128-csharp, string output | 542.3 | 575.6–594.2 | ✓ | 0b85bb9 |
| go | decimal128-go, string output | 546.5 | 553.1–599.0 | ✓ | f172276 |
| c | decimal128-c-libbid | 577.3 | 620.6–627.9 | ✓ | 1fbd4d1 |
| java | decimal128-java, string output | 627.5 | 704.9–1,129.3 | ✓ | aa087b4 |
| c | decnumber | 671.9 | 724.4–734.1 | ✓ | decNumber-3.68 |
| swift | decimal128-swift, string output | 770.2 | 822.5–838.3 | ✓ | 583e333 |
| c | libbid | 783.1 | 842.7–848.2 | ✓ | Intel-RDFP-20U4 |
| kotlin | decimal128-kotlin, string output | 821.7 ⚠ | 1,008.2–1,475.3 | ✓ | bc61c75 |
| java | bigdecimal | 2,918.3 | 3,345.0–3,804.2 | ✓ | BigDecimal-JDK21.0.11 |

> c libbid: libbid's string conversion is `bid128_to_string` plus `bid_to_gda_string`, a re-layout into decNumber's string form so the transcript matches the golden; the re-layout is about 29% of this row's compute (all string conversion ≈ 55%). d128 and decNumber format in one step.
> ⚠ kotlin d128-str: external clock 1,236.2 ns/rec = 1.50× the harness's value.

#### euro_conversion — Intel i7-8650U

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| c | decimal128-c | **1,203.2** | 1,206.0–1,229.1 | ✓ | 7ef7bf2 |
| c | decimal128-c-libbid | 1,736.8 | 1,744.5–1,861.9 | ✓ | 1fbd4d1 |
| go | decimal128-go | 2,052.6 | 2,066.2–2,213.8 | ✓ | 33250f5 |
| c | decnumber | 2,272.3 | 2,278.7–2,310.9 | ✓ | decNumber-3.68 |
| c | libbid | 2,420.8 | 2,431.9–2,470.7 | ✓ | Intel-RDFP-20U4 |

> c libbid: libbid's string conversion is `bid128_to_string` plus `bid_to_gda_string`, a re-layout into decNumber's string form so the transcript matches the golden; the re-layout is about 29% of this row's compute (all string conversion ≈ 55%). d128 and decNumber format in one step.

#### mortgagemath — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| go | mathdecimal | **8,412.4** | 8,441.6–8,698.5 | ✓ | 882c30baa0 |
| rust | decimal128-rust | 8,995.1 | 9,236.2–9,525.4 | ✓ | da424d0 |
| c | decimal128-c-synth | 9,294.5 | 9,412.7–9,940.7 | ✓ | 7ef7bf2 |
| zig | decimal128-zig | 9,353.6 | 9,357.4–9,384.5 | ✓ | 050beba |
| c | decimal128-c | 9,374.6 | 9,375.6–9,464.7 | ✓ | 7ef7bf2 |
| swift | decimal128-swift | 9,851.2 | 9,857.6–10,625.5 | ✓ | 583e333 |
| go | decimal128-go | 10,851.3 | 10,856.4–10,920.9 | ✓ | f172276 |
| c | decimal128-c-libbid | 11,398.7 | 11,405.3–12,162.5 | ✓ | 1fbd4d1 |
| csharp | decimal128-csharp | 15,234.8 | 15,238.8–15,288.5 | ✓ | 0b85bb9 |
| java | decimal128-java | 17,241.3 | 17,281.3–18,663.9 | ✓ | aa087b4 |
| kotlin | decimal128-kotlin | 19,815.7 | 19,850.6–21,765.3 | ✓ | bc61c75 |
| c | libbid | 31,191.2 | 31,288.8–31,752.3 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 62,549.5 | 62,603.6–63,995.2 | ✓ | decNumber-3.68 |

#### mortgagemath — Intel i7-8650U

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| go | mathdecimal | **15,656.5** | 15,664.1–15,805.4 | ✓ | 882c30ba |
| c | decimal128-c | 18,150.6 | 18,153.6–18,502.2 | ✓ | 7ef7bf2 |
| c | decimal128-c-synth | 19,555.9 | 19,564.2–19,644.5 | ✓ | 7ef7bf2 |
| go | decimal128-go | 21,423.7 | 21,436.1–21,557.8 | ✓ | 33250f5 |
| c | decimal128-c-libbid | 26,005.2 | 26,013.5–26,169.4 | ✓ | 1fbd4d1 |
| c | libbid | 78,378.8 | 78,449.5–78,767.3 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 150,944.1 | 151,044.7–151,768.8 | ✓ | decNumber-3.68 |

#### risk_management — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| zig | decimal128-zig | **2,800.0** | 2,812.5–2,939.6 | 20/20 | 050beba |
| rust | decimal128-rust | 2,889.6 | 2,895.8–3,022.9 | 20/20 | da424d0 |
| c | decimal128-c | 3,068.8 | 3,083.3–3,387.5 | 20/20 | 7ef7bf2 |
| swift | decimal128-swift | 3,614.6 | 3,881.2–3,995.8 | 20/20 | 583e333 |
| go | decimal128-go | 4,068.8 | 4,385.4–4,618.8 | 20/20 | f172276 |
| go | decimal128-go, string output | 4,358.4 | 4,397.9–4,962.5 | 20/20 | f172276 |
| c | decimal128-c-libbid | 4,437.5 | 4,450.0–4,787.5 | 20/20 | 1fbd4d1 |
| csharp | decimal128-csharp | 4,495.8 | 4,839.6–4,908.4 | 20/20 | 0b85bb9 |
| java | decimal128-java | 5,841.7 | 6,033.3–8,670.0 | 20/20 | aa087b4 |
| kotlin | decimal128-kotlin | 6,000.0 | 6,143.8–6,456.5 | 20/20 | bc61c75 |
| java | decimal128-java, string output | 6,108.4 | 6,262.5–6,566.9 | 20/20 | aa087b4 |
| kotlin | decimal128-kotlin, string output | 6,237.5 | 6,337.5–6,685.4 | 20/20 | bc61c75 |
| c | libbid | 15,389.6 | 15,412.5–16,513.1 | 15/20 † | Intel-RDFP-20U4 |
| java | bigdecimal | 37,212.5 ⚠ | 42,233.3–45,506.2 | 20/20 | BigDecimal-JDK21.0.11 |
| c | decnumber | 53,322.9 | 57,176.0–57,643.8 | 20/20 | decNumber-3.68 |

> c libbid: `POWER` maps to libbid's general `bid128_pow` for both risk's integer exponent (the 5-year forecast) and its fractional one (1/12); decimal128-c uses `d128_pown` for the integer case and `d128_pow` for the fractional one. libbid has no integer-exponent power.
> † c libbid: faithfully rounded — 1 ULP high on the 5 hardest-tie predictions, so 5 of 20 outputs are not correctly rounded and it fails the gate
> ⚠ java bigdecimal: external clock 48,728.4 ns/rec = 1.31× the harness's value.

#### risk_management — Intel i7-8650U

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| c | decimal128-c | **11,920.5** | 11,954.1–12,132.1 | 20/20 | 7ef7bf2 |
| c | decimal128-c-libbid | 13,168.4 | 13,211.9–13,377.1 | 20/20 | 1fbd4d1 |
| go | decimal128-go | 13,736.0 | 13,826.6–23,098.8 | 20/20 | 33250f5 |
| c | libbid | 35,835.4 | 35,938.8–36,166.9 | 15/20 † | Intel-RDFP-20U4 |
| c | decnumber | 138,702.8 | 138,958.6–139,826.7 | 20/20 | decNumber-3.68 |

> c libbid: `POWER` maps to libbid's general `bid128_pow` for both risk's integer exponent (the 5-year forecast) and its fractional one (1/12); decimal128-c uses `d128_pown` for the integer case and `d128_pow` for the fractional one. libbid has no integer-exponent power.
> † c libbid: faithfully rounded — 1 ULP high on the 5 hardest-tie predictions, so 5 of 20 outputs are not correctly rounded and it fails the gate

#### tax_preparation — Apple M3 Pro

| sub | lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|---|--:|--:|:--:|---|
| ca | zig | decimal128-zig | **219.9** | 238.1–243.1 | ✓ | 050beba |
| ca | rust | decimal128-rust | 230.8 | 248.4–255.2 | ✓ | da424d0 |
| ca | swift | decimal128-swift | 234.3 | 251.3–282.6 | ✓ | 583e333 |
| ca | c | decimal128-c | 244.5 | 260.0–265.4 | ✓ | 7ef7bf2 |
| ca | csharp | decimal128-csharp | 302.8 | 304.7–310.1 | ✓ | 0b85bb9 |
| ca | csharp | decimal128-csharp, string output | 329.0 | 331.3–346.5 | ✓ | 0b85bb9 |
| ca | go | decimal128-go | 331.3 | 347.4–396.2 | ✓ | f172276 |
| ca | c | decimal128-c-libbid | 402.5 | 426.3–459.0 | ✓ | 1fbd4d1 |
| ca | java | decimal128-java, string output | 462.5 ⚠ | 488.9–584.5 | ✓ | aa087b4 |
| ca | java | decimal128-java | 467.7 ⚠ | 471.5–599.3 | ✓ | aa087b4 |
| ca | kotlin | decimal128-kotlin | 558.2 ⚠ | 563.3–604.4 | ✓ | bc61c75 |
| ca | kotlin | decimal128-kotlin, string output | 608.2 ⚠ | 612.2–672.9 | ✓ | bc61c75 |
| ca | c | decnumber | 701.3 | 705.7–767.5 | ✓ | decNumber-3.68 |
| ca | c | libbid | 767.2 | 773.9–835.6 | ✓ | Intel-RDFP-20U4 |
| ca | java | bigdecimal | 1,270.0 ⚠ | 1,511.7–1,740.4 | ✓ | BigDecimal-JDK21.0.11 |
| fed | zig | decimal128-zig | **1,230.2** | 1,258.1–1,369.9 | ✓ | 050beba |
| fed | swift | decimal128-swift | 1,269.2 | 1,328.0–1,544.2 | ✓ | 583e333 |
| fed | c | decimal128-c | 1,394.1 | 1,412.0–1,517.9 | ✓ | 7ef7bf2 |
| fed | rust | decimal128-rust | 1,476.1 | 1,546.4–1,641.5 | ✓ | da424d0 |
| fed | go | decimal128-go | 1,741.4 | 1,779.4–2,023.4 | ✓ | f172276 |
| fed | csharp | decimal128-csharp | 2,080.8 | 2,094.4–2,125.9 | ✓ | 0b85bb9 |
| fed | c | decimal128-c-libbid | 2,213.0 | 2,232.4–2,426.8 | ✓ | 1fbd4d1 |
| fed | csharp | decimal128-csharp, string output | 2,286.1 | 2,313.0–2,358.3 | ✓ | 0b85bb9 |
| fed | kotlin | decimal128-kotlin | 2,611.8 | 2,666.7–2,877.2 | ✓ | bc61c75 |
| fed | java | decimal128-java | 2,679.8 | 2,714.9–2,812.5 | ✓ | aa087b4 |
| fed | kotlin | decimal128-kotlin, string output | 2,873.8 | 2,942.9–3,238.1 | ✓ | bc61c75 |
| fed | java | decimal128-java, string output | 2,925.2 | 2,989.0–3,214.5 | ✓ | aa087b4 |
| fed | c | libbid | 3,402.3 | 3,421.0–3,748.6 | ✓ | Intel-RDFP-20U4 |
| fed | c | decnumber | 4,351.4 | 4,375.0–4,713.8 | ✓ | decNumber-3.68 |
| fed | java | bigdecimal | 7,675.6 | 8,220.3–9,208.1 | ✓ | BigDecimal-JDK21.0.11 |
| nc | c | decimal128-c | **364.7** | 392.6–407.3 | ✓ | 7ef7bf2 |
| nc | swift | decimal128-swift | 380.1 | 399.7–463.2 | ✓ | 583e333 |
| nc | rust | decimal128-rust | 383.6 | 413.4–418.6 | ✓ | da424d0 |
| nc | zig | decimal128-zig | 392.7 | 421.7–437.0 | ✓ | 050beba |
| nc | go | decimal128-go | 472.4 | 479.9–526.8 | ✓ | f172276 |
| nc | csharp | decimal128-csharp | 523.2 | 526.1–531.4 | ✓ | 0b85bb9 |
| nc | kotlin | decimal128-kotlin | 542.8 ⚠ | 555.0–656.1 | ✓ | bc61c75 |
| nc | java | decimal128-java | 546.1 ⚠ | 555.6–599.0 | ✓ | aa087b4 |
| nc | csharp | decimal128-csharp, string output | 563.8 | 566.5–580.0 | ✓ | 0b85bb9 |
| nc | java | decimal128-java, string output | 617.8 ⚠ | 666.9–807.6 | ✓ | aa087b4 |
| nc | c | decimal128-c-libbid | 643.4 | 692.8–720.6 | ✓ | 1fbd4d1 |
| nc | kotlin | decimal128-kotlin, string output | 664.5 ⚠ | 693.8–782.3 | ✓ | bc61c75 |
| nc | c | decnumber | 1,018.1 | 1,090.9–1,109.4 | ✓ | decNumber-3.68 |
| nc | c | libbid | 1,328.3 | 1,340.0–1,389.4 | ✓ | Intel-RDFP-20U4 |
| nc | java | bigdecimal | 2,129.5 ⚠ | 2,462.0–2,818.8 | ✓ | BigDecimal-JDK21.0.11 |

> ⚠ decimal128-java, string output, ca: external clock 911.1 ns/rec = 1.97× the harness's value.
> ⚠ decimal128-java ca: external clock 817.5 ns/rec = 1.75× the harness's value.
> ⚠ decimal128-kotlin ca: external clock 1,054.1 ns/rec = 1.89× the harness's value.
> ⚠ decimal128-kotlin, string output, ca: external clock 1,116.8 ns/rec = 1.84× the harness's value.
> c libbid: libbid's string conversion includes the `bid_to_gda_string` re-layout into decNumber's string form, about 14–17% of this row's compute.
> ⚠ java bigdecimal ca: external clock 2,186.2 ns/rec = 1.72× the harness's value.
> ⚠ decimal128-kotlin nc: external clock 1,286.1 ns/rec = 2.37× the harness's value.
> ⚠ decimal128-java nc: external clock 1,148.9 ns/rec = 2.10× the harness's value.
> ⚠ decimal128-java, string output, nc: external clock 1,265.2 ns/rec = 2.05× the harness's value.
> ⚠ decimal128-kotlin, string output, nc: external clock 1,374.9 ns/rec = 2.07× the harness's value.
> ⚠ java bigdecimal nc: external clock 5,730.4 ns/rec = 2.69× the harness's value.

> java and kotlin: the harness runs untimed passes for 2 s before timing (§1.4). Without the warm-up, decimal128-java measured 12,984 ns on fed, decimal128-kotlin about 10,300 and Java BigDecimal 10,633; ca and nc moved by under 10%.

#### tax_preparation — Intel i7-8650U

| sub | lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|---|--:|--:|:--:|---|
| ca | c | decimal128-c | **905.7** | 907.6–925.8 | ✓ | 7ef7bf2 |
| ca | go | decimal128-go | 1,007.4 | 1,011.7–1,049.4 | ✓ | 33250f5 |
| ca | c | decimal128-c-libbid | 1,212.3 | 1,215.1–1,240.0 | ✓ | 1fbd4d1 |
| ca | c | libbid | 1,867.9 | 1,874.3–1,917.5 | ✓ | Intel-RDFP-20U4 |
| ca | c | decnumber | 2,935.4 | 2,941.6–2,998.7 | ✓ | decNumber-3.68 |
| fed | go | decimal128-go | **4,854.1** | 4,889.4–5,100.4 | ✓ | 33250f5 |
| fed | c | decimal128-c | 6,375.9 | 6,411.9–6,588.0 | ✓ | 7ef7bf2 |
| fed | c | decimal128-c-libbid | 6,865.8 | 6,899.5–7,199.6 | ✓ | 1fbd4d1 |
| fed | c | libbid | 10,097.9 | 10,162.7–10,424.8 | ✓ | Intel-RDFP-20U4 |
| fed | c | decnumber | 14,470.0 | 14,563.1–14,986.0 | ✓ | decNumber-3.68 |
| nc | go | decimal128-go | **1,623.8** | 1,632.7–1,754.5 | ✓ | 33250f5 |
| nc | c | decimal128-c | 1,736.4 | 1,746.7–1,778.8 | ✓ | 7ef7bf2 |
| nc | c | decimal128-c-libbid | 1,780.0 | 1,787.7–1,823.5 | ✓ | 1fbd4d1 |
| nc | c | libbid | 3,017.3 | 3,028.3–3,093.0 | ✓ | Intel-RDFP-20U4 |
| nc | c | decnumber | 4,884.6 | 4,895.0–4,994.1 | ✓ | decNumber-3.68 |

> c libbid: libbid's string conversion includes the `bid_to_gda_string` re-layout into decNumber's string form, about 14–17% of this row's compute.

#### taxi_trips — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| zig | decimal128-zig | **66.3** | 66.4–67.0 | ✓ | 050beba |
| c | decimal128-c-synth | 70.4 | 72.7–73.2 | ✓ | 7ef7bf2 |
| rust | decimal128-rust | 71.3 | 71.6–72.0 | ✓ | da424d0 |
| c | decimal128-c | 71.3 | 72.5–72.9 | ✓ | 7ef7bf2 |
| go | mathdecimal | 80.6 | 80.8–81.3 | ✓ | 882c30baa0 |
| swift | decimal128-swift | 86.2 | 86.2–86.6 | ✓ | 583e333 |
| c | decimal128-c-libbid | 105.6 ⚠ | 105.7–106.4 | ✓ | 1fbd4d1 |
| csharp | decimal128-csharp | 115.9 | 115.9–116.3 | ✓ | 0b85bb9 |
| go | decimal128-go | 121.7 | 121.8–122.5 | ✓ | f172276 |
| java | decimal128-java | 184.7 | 185.5–199.4 | ✓ | aa087b4 |
| kotlin | decimal128-kotlin | 217.8 | 218.3–225.0 | ✓ | bc61c75 |
| c | libbid | 391.1 | 391.3–412.7 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 631.2 | 631.4–633.5 | ✓ | decNumber-3.68 |

> ⚠ c c-libbid: external clock 93.2 ns/rec = 0.88× the harness's value.

#### taxi_trips — Intel i7-8650U

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| c | decimal128-c | **188.4** | 188.4–188.9 | ✓ | 7ef7bf2 |
| c | decimal128-c-synth | 188.4 | 188.5–188.8 | ✓ | 7ef7bf2 |
| go | mathdecimal | 219.0 | 219.2–219.5 | ✓ | 882c30ba |
| c | decimal128-c-libbid | 299.0 | 299.1–299.7 | ✓ | 1fbd4d1 |
| go | decimal128-go | 305.9 | 306.1–307.6 | ✓ | 33250f5 |
| c | libbid | 929.8 | 930.3–932.2 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 1,510.8 | 1,512.1–1,518.2 | ✓ | decNumber-3.68 |

#### telco — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| rust | decimal128-rust | **15.7** | 16.4–16.6 | ✓ | da424d0 |
| zig | decimal128-zig | 15.8 | 15.9–16.3 | ✓ | 050beba |
| c | decimal128-c | 17.2 | 17.6–17.6 | ✓ | 7ef7bf2 |
| c | decimal128-c-synth | 17.4 | 17.6–17.6 | ✓ | 7ef7bf2 |
| go | decimal128-go | 25.1 | 25.1–25.3 | ✓ | f172276 |
| swift | decimal128-swift | 26.4 | 27.0–27.4 | ✓ | 583e333 |
| c | decimal128-c-libbid | 29.6 | 30.8–30.9 | ✓ | 1fbd4d1 |
| go | decimal128-go, string output | 32.8 | 33.1–33.4 | ✓ | f172276 |
| csharp | decimal128-csharp | 34.3 | 34.4–35.1 | ✓ | 0b85bb9 |
| java | decimal128-java | 38.4 | 38.7–40.6 | ✓ | aa087b4 |
| kotlin | decimal128-kotlin | 39.9 | 40.0–47.5 | ✓ | bc61c75 |
| csharp | decimal128-csharp, string output | 41.6 | 41.9–42.1 | ✓ | 0b85bb9 |
| java | decimal128-java, string output | 47.8 | 48.2–50.4 | ✓ | aa087b4 |
| kotlin | decimal128-kotlin, string output | 49.2 | 49.6–50.8 | ✓ | bc61c75 |
| csharp | systemdecimal | 101.3 | 101.6–103.2 | ✓ | System.Decimal-.NET10.0.16 |
| c | libbid | 113.9 | 115.9–118.3 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 125.4 | 125.4–128.1 | ✓ | decNumber-3.68 |
| java | bigdecimal | 130.8 | 131.4–159.5 | ✓ | BigDecimal-JDK21.0.11 |
| kotlin | bigdecimal | 133.4 | 133.7–138.0 | ✓ | BigDecimal-JDK21.0.11 |
| swift | foundation | 2,869.0 | 2,892.6–2,945.3 | ✓ | Foundation-Version 26.6.2 (Build 25G83) |

> swift foundation: Foundation's Decimal drops trailing zeros, so the harness tells its formatter that amounts have two decimal places and it pads the zeros back (§4); the time includes that padding.

#### telco — Intel i7-8650U

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| c | decimal128-c-synth | **46.1** | 46.1–46.3 | ✓ | 7ef7bf2 |
| c | decimal128-c | 46.2 | 46.2–47.3 | ✓ | 7ef7bf2 |
| c | decimal128-c-libbid | 67.9 | 67.9–68.2 | ✓ | 1fbd4d1 |
| go | decimal128-go | 86.0 | 86.1–90.8 | ✓ | 33250f5 |
| c | libbid | 251.8 | 251.9–252.9 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 254.6 | 254.7–255.2 | ✓ | decNumber-3.68 |

</div>
