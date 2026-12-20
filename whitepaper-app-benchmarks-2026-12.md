---
layout: default
permalink: /whitepapers/app-benchmarks-2026-12.html
title: "Application Benchmarks, December 2026 — Decimal128"
description: "Seven decimal applications timed on Apple M3 Pro and Intel i7-8650U: decimal128-c and decimal128-go against Intel libbid, decimal128-c-libbid, decNumber and Go's built-in decimal128."
heading: "Application Benchmarks (December 2026)"
---

<div class="whitepaper" markdown="1">

*Results of 2026-12-19.*

<div class="whitepaper-abstract" markdown="1">

**Abstract.** Seven applications that compute with decimal numbers (banking, currency conversion, mortgage amortization, stock risk, tax returns, taxi fares and the Telco billing benchmark) were run with every decimal implementation available to them, on two machines: an Apple M3 Pro (arm64) and an Intel Core i7-8650U (x86_64). Every implementation's output was checked against a golden transcript. In C, decimal128-c is faster than Intel's libbid on every application on every machine, by a geometric mean of 3.38× on the M3 Pro and 2.74× on the i7-8650U, and faster than decNumber by 5.29× and 4.42×. decimal128-c-libbid, a drop-in replacement for libbid, sits between the two: decimal128-c is 1.51× and 1.28× faster. decimal128-c-bid, which runs decimal128-c's algorithms on values stored in libbid's BID128 encoding, is 1.09× and 1.09× slower than decimal128-c. In Go, the experimental built-in decimal128 type (math/decimal) is faster than decimal128-go on both workloads that have it.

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
| **decimal128-go**, **-csharp**, **-java**, **-kotlin**, **-swift**, **-zig**, **-rust** | the same library ported to each language | Go 33250f5, C# ca3a6bb, Java 55c1a3b, Kotlin 946b823, Swift caa1ca3, Zig 52e1933, Rust 5253599 |
| **libbid** | Intel Decimal Floating-Point Math Library | 2.0 Update 4 |
| **decnumber** | IBM decNumber, decQuad module | 3.68 |
| **math/decimal** | Go's experimental built-in decimal128 type (`GOEXPERIMENT=decimal`) | go-decimal 882c30baa0 |
| **BigDecimal**, **System.Decimal** | Java/Kotlin and C# standard decimal types | JDK 21.0.11, .NET 10.0.16 |

### 1.4 Method

The figure reported is **compute**: nanoseconds per record for the application's arithmetic loop, after the input is loaded and before output is written, excluding process start-up. Each implementation runs in three separate processes; the figure is the fastest sample of all of them. On the JVM and CLR the loop is warmed first. On the M3 Pro, every implementation in every language ran in one interleaved run, except decimal128-swift, which was rerun later the same day after a fix to the Swift benchmark harnesses: they had called the library through unspecialized generic code and built a `String` for every value they printed, so they measured mostly harness overhead; decimal128-swift itself was also fixed to write every value straight into the output buffer, as decimal128-c does, rather than build a `String` and copy it. The C risk_management figures, on both machines and for every C implementation, also come from a later rerun the same day: the C harness's decimal128-c build had rescaled each value by converting the exponent to an integer and building the quantum with scaleB before every quantize, three library calls where libbid's build and every other language quantize to a stored 0.01 or 0.0001; it now does the same. mortgagemath and taxi_trips gained Swift, C#, Java, Kotlin, Zig and Rust versions the same evening, and were rerun on the M3 Pro in every language except math/decimal, whose figures are from the earlier run. decimal128-zig was then rerun on all three of its applications after a fix that gives its add, subtract, multiply, quantize, divide and compare decimal128-c's calling structure. On the i7-8650U, the C implementations ran in one interleaved run and the Go implementations in a second run. A ratio in this report is the other implementation's time divided by the decimal128 port's, so **a ratio above 1× means the decimal128 port is faster**, except in §3, where the ratio is math/decimal ÷ decimal128-go.

tax_preparation computes one return per form, so its compute figures come from short samples and are the least stable in the report.

## 2. C: decimal128-c against the other C implementations

Time relative to decimal128-c on the same machine (above 1× means decimal128-c is faster).

#### Apple M3 Pro

| App | decimal128-c ns/rec | decimal128-c-libbid | libbid | decnumber |
|---|--:|--:|--:|--:|
| banking | 582.3 | 1.14× | 1.84× | 2.62× |
| euro_conversion | 272.0 | 2.13× | 2.90× | 2.48× |
| mortgagemath | 9,347.3 | 1.24× | 3.37× | 6.70× |
| risk_management | 3,075.0 | 1.44× | 4.99× (15/20 †) | 17.31× |
| tax ca | 350.8 | 1.56× | 2.58× | 4.02× |
| tax fed | 1,789.4 | 1.46× | 2.15× | 3.47× |
| tax nc | 497.7 | 1.82× | 3.19× | 4.94× |
| taxi_trips | 72.3 | 1.38× | 5.42× | 8.67× |
| telco | 17.4 | 1.71× | 6.75× | 7.22× |
| **geomean** | | **1.51×** | **3.38×** | **5.29×** |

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

The decimal128-c figures here differ slightly from the ones above, which come from another run.

## 3. Go: decimal128-go against math/decimal

Go's built-in decimal128 is in two of the applications. Time in ns per record; the ratio is math/decimal ÷ decimal128-go, so **below 1× means math/decimal is faster**. The two Go arms are built by different Go toolchains (§1.2 and §1.3).

| App | Apple M3 Pro decimal128-go | Apple M3 Pro math/decimal | ratio | Intel i7-8650U decimal128-go | Intel i7-8650U math/decimal | ratio |
|---|--:|--:|--:|--:|--:|--:|
| mortgagemath | 11,287.1 | 8,412.4 | 0.75× | 21,423.7 | 15,656.5 | 0.73× |
| taxi_trips | 122.6 | 80.6 | 0.66× | 305.9 | 219.0 | 0.72× |

## 4. Across languages (Apple M3 Pro)

Compute time of each language's port (decimal128-c, decimal128-go, and so on), ns per record. Every language runs mortgagemath and taxi_trips; the four UW-Madison applications have no Zig or Rust version, and telco has no Rust version.

| App | c | go | swift | csharp | java | kotlin | zig | rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| banking | 582.3 | 718.4 | 1,132.9 | 586.6 | 890.1 | 757.5 | – | – |
| euro_conversion | 272.0 | 841.0 | 778.1 | 619.4 | 953.3 | 932.5 | – | – |
| mortgagemath | 9,347.3 | 11,294.6 | 9,743.3 | 15,266.2 | 17,023.6 | 19,561.6 | 9,333.5 | 9,424.3 |
| risk_management | 3,075.0 | 4,352.1 | 3,702.1 | 5,627.1 | 7,479.2 | 7,835.4 | – | – |
| tax ca | 350.8 | 424.1 | 900.4 | 6,976.6 | 1,249.5 | 3,778.8 | – | – |
| tax fed | 1,789.4 | 2,153.4 | 10,583.4 | 29,343.8 | 18,562.5 | 17,708.3 | – | – |
| tax nc | 497.7 | 673.8 | 1,170.1 | 11,150.0 | 2,064.6 | 5,432.9 | – | – |
| taxi_trips | 72.3 | 123.0 | 128.1 | 115.8 | 247.2 | 221.8 | 68.7 | 73.9 |
| telco | 17.4 | 43.0 | 28.8 | 40.3 | 51.9 | 64.0 | 20.9 | – |

Each language's own decimal type, relative to that language's decimal128 port (above 1× means the port is faster): Java BigDecimal is 1.18×–5.38× slower across the seven workloads it runs; on telco, Kotlin's BigDecimal is 2.04× slower and C#'s System.Decimal 2.57× slower. Swift Foundation's Decimal fails telco's check (it prints 57628.3 for 57628.30) and is not timed.

## Appendix: every result

Each table is one application on one machine, fastest first. **p10–p90** is the spread of the second half of the samples; a wide range means the figure is not stable. **correct**: ✓ = byte-exact against the golden; *n*/20 = correctly rounded outputs (risk_management); † = faithful-rounding near-miss. ⚠ = the runner's external clock disagrees with the harness's own clock.

#### banking — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| c | decimal128-c | **582.3** | 584.2–595.8 | ✓ | 7ef7bf2 |
| csharp | decimal128-csharp | 586.6 | 593.2–1,091.6 | ✓ | ca3a6bb |
| c | decimal128-c-libbid | 661.2 | 664.3–672.6 | ✓ | 1fbd4d1 |
| go | decimal128-go | 718.4 | 723.4–930.8 | ✓ | 33250f5 |
| kotlin | decimal128-kotlin | 757.5 | 809.0–1,213.9 | ✓ | 946b823 |
| java | decimal128-java | 890.1 | 1,010.8–1,491.4 | ✓ | 55c1a3b |
| c | libbid | 1,073.7 | 1,121.8–1,173.5 | ✓ | Intel-RDFP-20U4 |
| swift | decimal128-swift | 1,132.9 | 1,139.9–1,222.2 | ✓ | caa1ca3 |
| c | decnumber | 1,527.9 | 1,622.7–1,647.4 | ✓ | decNumber-3.68 |
| java | bigdecimal | 3,026.7 | 3,099.4–3,344.0 | ✓ | BigDecimal-JDK21.0.11 |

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
| c | decimal128-c | **272.0** | 291.8–294.3 | ✓ | 7ef7bf2 |
| c | decimal128-c-libbid | 578.3 | 622.1–636.7 | ✓ | 1fbd4d1 |
| csharp | decimal128-csharp | 619.4 | 623.1–639.8 | ✓ | ca3a6bb |
| c | decnumber | 673.3 | 724.2–739.6 | ✓ | decNumber-3.68 |
| swift | decimal128-swift | 778.1 | 790.0–850.2 | ✓ | caa1ca3 |
| c | libbid | 788.5 | 842.7–852.0 | ✓ | Intel-RDFP-20U4 |
| go | decimal128-go | 841.0 | 849.8–925.8 | ✓ | 33250f5 |
| kotlin | decimal128-kotlin | 932.5 | 1,043.2–1,482.7 | ✓ | 946b823 |
| java | decimal128-java | 953.3 | 1,027.4–1,431.7 | ✓ | 55c1a3b |
| java | bigdecimal | 2,856.2 ⚠ | 3,316.6–3,815.0 | ✓ | BigDecimal-JDK21.0.11 |

> c libbid: libbid's string conversion is `bid128_to_string` plus `bid_to_gda_string`, a re-layout into decNumber's string form so the transcript matches the golden; the re-layout is about 29% of this row's compute (all string conversion ≈ 55%). decimal128-c and decNumber format in one step.
> ⚠ java bigdecimal: external clock 3,599.1 ns/rec = 1.26× the harness's value.

#### euro_conversion — Intel i7-8650U

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| c | decimal128-c | **1,203.2** | 1,206.0–1,229.1 | ✓ | 7ef7bf2 |
| c | decimal128-c-libbid | 1,736.8 | 1,744.5–1,861.9 | ✓ | 1fbd4d1 |
| go | decimal128-go | 2,052.6 | 2,066.2–2,213.8 | ✓ | 33250f5 |
| c | decnumber | 2,272.3 | 2,278.7–2,310.9 | ✓ | decNumber-3.68 |
| c | libbid | 2,420.8 | 2,431.9–2,470.7 | ✓ | Intel-RDFP-20U4 |

> c libbid: libbid's string conversion is `bid128_to_string` plus `bid_to_gda_string`, a re-layout into decNumber's string form so the transcript matches the golden; the re-layout is about 29% of this row's compute (all string conversion ≈ 55%). decimal128-c and decNumber format in one step.

#### mortgagemath — Apple M3 Pro

| lang | impl | compute ns/rec | p10–p90 | correct | version |
|---|---|--:|--:|:--:|---|
| go | mathdecimal | **8,412.4** | 8,441.6–8,698.5 | ✓ | 882c30baa0 |
| zig | decimal128-zig | 9,333.5 | 9,338.0–9,429.8 | ✓ | 52e1933 |
| c | decimal128-c-synth | 9,344.3 | 9,346.6–9,975.3 | ✓ | 7ef7bf2 |
| c | decimal128-c | 9,347.3 | 9,353.1–9,580.6 | ✓ | 7ef7bf2 |
| rust | decimal128-rust | 9,424.3 | 9,426.2–9,489.5 | ✓ | 5253599 |
| swift | decimal128-swift | 9,743.3 | 9,753.7–10,493.0 | ✓ | caa1ca3 |
| go | decimal128-go | 11,294.6 | 11,299.1–11,361.7 | ✓ | 33250f5 |
| c | decimal128-c-libbid | 11,607.2 | 11,671.7–12,137.9 | ✓ | 1fbd4d1 |
| csharp | decimal128-csharp | 15,266.2 | 15,267.3–15,389.2 | ✓ | ca3a6bb |
| java | decimal128-java | 17,023.6 | 17,038.6–17,226.2 | ✓ | 55c1a3b |
| kotlin | decimal128-kotlin | 19,561.6 | 19,590.2–20,056.4 | ✓ | 946b823 |
| c | libbid | 31,467.8 | 31,475.4–31,672.2 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 62,662.7 | 62,768.5–63,555.4 | ✓ | decNumber-3.68 |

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
| c | decimal128-c | **3,075.0** | 3,093.8–3,366.7 | 20/20 | 7ef7bf2 |
| swift | decimal128-swift | 3,702.1 | 3,722.9–4,008.3 | 20/20 | caa1ca3 |
| go | decimal128-go | 4,352.1 | 4,437.5–4,891.6 | 20/20 | 33250f5 |
| c | decimal128-c-libbid | 4,437.5 | 4,445.9–4,833.4 | 20/20 | 1fbd4d1 |
| csharp | decimal128-csharp | 5,627.1 | 5,666.7–5,820.8 | 20/20 | ca3a6bb |
| java | decimal128-java | 7,479.2 | 7,952.1–8,554.2 | 20/20 | 55c1a3b |
| kotlin | decimal128-kotlin | 7,835.4 | 8,410.4–9,022.9 | 20/20 | 946b823 |
| c | libbid | 15,347.9 | 15,366.6–16,164.6 | 15/20 † | Intel-RDFP-20U4 |
| java | bigdecimal | 40,239.6 | 44,101.8–47,310.4 | 20/20 | BigDecimal-JDK21.0.11 |
| c | decnumber | 53,237.5 | 53,456.3–57,486.2 | 20/20 | decNumber-3.68 |

> c libbid: `POWER` maps to libbid's general `bid128_pow` for both risk's integer exponent (the 5-year forecast) and its fractional one (1/12); decimal128-c uses `d128_pown` for the integer case and `d128_pow` for the fractional one. libbid has no integer-exponent power.
> † c libbid: faithfully rounded — 1 ULP high on the 5 hardest-tie predictions, so 5 of 20 outputs are not correctly rounded and it fails the gate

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
| ca | c | decimal128-c | **350.8** ⚠ | 460.2–537.3 | ✓ | 7ef7bf2 |
| ca | go | decimal128-go | 424.1 | 434.3–476.0 | ✓ | 33250f5 |
| ca | c | decimal128-c-libbid | 546.6 | 649.9–743.8 | ✓ | 1fbd4d1 |
| ca | swift | decimal128-swift | 900.4 | 974.2–987.1 | ✓ | caa1ca3 |
| ca | c | libbid | 904.7 | 1,011.6–1,096.8 | ✓ | Intel-RDFP-20U4 |
| ca | java | decimal128-java | 1,249.5 | 1,362.2–1,848.1 | ✓ | 55c1a3b |
| ca | c | decnumber | 1,411.4 | 1,416.7–1,534.0 | ✓ | decNumber-3.68 |
| ca | java | bigdecimal | 2,064.7 | 2,361.7–2,961.5 | ✓ | BigDecimal-JDK21.0.11 |
| ca | kotlin | decimal128-kotlin | 3,778.8 ⚠ | 4,147.4–4,744.4 | ✓ | 946b823 |
| ca | csharp | decimal128-csharp | 6,976.6 ⚠ | 7,567.7–9,716.1 | ✓ | ca3a6bb |
| fed | c | decimal128-c | **1,789.4** | 1,943.9–2,116.7 | ✓ | 7ef7bf2 |
| fed | go | decimal128-go | 2,153.4 | 2,211.9–2,403.4 | ✓ | 33250f5 |
| fed | c | decimal128-c-libbid | 2,605.3 | 2,798.3–2,857.5 | ✓ | 1fbd4d1 |
| fed | c | libbid | 3,847.2 | 4,123.4–4,253.1 | ✓ | Intel-RDFP-20U4 |
| fed | c | decnumber | 6,201.0 | 6,651.9–6,781.9 | ✓ | decNumber-3.68 |
| fed | swift | decimal128-swift | 10,583.4 | 10,762.5–11,466.7 | ✓ | caa1ca3 |
| fed | kotlin | decimal128-kotlin | 17,708.3 | 19,361.2–23,780.6 | ✓ | 946b823 |
| fed | java | decimal128-java | 18,562.5 | 19,263.8–23,166.7 | ✓ | 55c1a3b |
| fed | java | bigdecimal | 21,866.8 | 24,454.1–31,558.4 | ✓ | BigDecimal-JDK21.0.11 |
| fed | csharp | decimal128-csharp | 29,343.8 | 30,521.0–39,354.1 | ✓ | ca3a6bb |
| nc | c | decimal128-c | **497.7** | 607.9–700.5 | ✓ | 7ef7bf2 |
| nc | go | decimal128-go | 673.8 | 697.8–762.2 | ✓ | 33250f5 |
| nc | c | decimal128-c-libbid | 905.0 | 1,052.3–1,130.3 | ✓ | 1fbd4d1 |
| nc | swift | decimal128-swift | 1,170.1 | 1,258.8–1,324.5 | ✓ | caa1ca3 |
| nc | c | libbid | 1,587.2 | 1,755.2–1,887.4 | ✓ | Intel-RDFP-20U4 |
| nc | java | decimal128-java | 2,064.6 | 2,442.1–3,593.3 | ✓ | 55c1a3b |
| nc | c | decnumber | 2,460.4 | 2,477.5–2,661.6 | ✓ | decNumber-3.68 |
| nc | kotlin | decimal128-kotlin | 5,432.9 ⚠ | 5,870.3–6,788.9 | ✓ | 946b823 |
| nc | java | bigdecimal | 7,101.2 | 7,550.6–8,271.4 | ✓ | BigDecimal-JDK21.0.11 |
| nc | csharp | decimal128-csharp | 11,150.0 ⚠ | 12,920.8–16,213.3 | ✓ | ca3a6bb |

> ⚠ decimal128-c ca: external clock 459.8 ns/rec = 1.31× the harness's value.
> c libbid: libbid's string conversion includes the `bid_to_gda_string` re-layout into decNumber's string form, about 14–17% of this row's compute.
> ⚠ decimal128-kotlin ca: external clock 1,687.0 ns/rec = 0.45× the harness's value.
> ⚠ decimal128-csharp ca: external clock 3,428.4 ns/rec = 0.49× the harness's value.
> ⚠ decimal128-kotlin nc: external clock 2,069.0 ns/rec = 0.38× the harness's value.
> ⚠ decimal128-csharp nc: external clock 5,340.8 ns/rec = 0.48× the harness's value.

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
| zig | decimal128-zig | **68.7** | 69.1–69.7 | ✓ | 52e1933 |
| c | decimal128-c-synth | 71.8 | 72.2–73.2 | ✓ | 7ef7bf2 |
| c | decimal128-c | 72.3 | 73.0–73.2 | ✓ | 7ef7bf2 |
| rust | decimal128-rust | 73.9 | 74.1–74.2 | ✓ | 5253599 |
| go | mathdecimal | 80.6 | 80.8–81.3 | ✓ | 882c30baa0 |
| c | decimal128-c-libbid | 99.7 | 99.9–106.3 | ✓ | 1fbd4d1 |
| csharp | decimal128-csharp | 115.8 | 115.8–115.9 | ✓ | ca3a6bb |
| go | decimal128-go | 123.0 | 123.1–123.3 | ✓ | 33250f5 |
| swift | decimal128-swift | 128.1 | 128.2–130.9 | ✓ | caa1ca3 |
| kotlin | decimal128-kotlin | 221.8 | 222.6–225.2 | ✓ | 946b823 |
| java | decimal128-java | 247.2 | 247.5–258.6 | ✓ | 55c1a3b |
| c | libbid | 391.8 | 392.4–418.9 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 627.2 | 627.9–630.6 | ✓ | decNumber-3.68 |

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
| c | decimal128-c-synth | **17.2** | 17.5–17.7 | ✓ | 7ef7bf2 |
| c | decimal128-c | 17.4 | 17.6–17.6 | ✓ | 7ef7bf2 |
| zig | decimal128-zig | 20.9 | 21.0–21.3 | ✓ | 52e1933 |
| swift | decimal128-swift | 28.8 | 29.8–30.7 | ✓ | caa1ca3 |
| c | decimal128-c-libbid | 29.7 | 30.8–30.9 | ✓ | 1fbd4d1 |
| csharp | decimal128-csharp | 40.3 | 40.4–40.6 | ✓ | ca3a6bb |
| go | decimal128-go | 43.0 | 43.0–44.6 | ✓ | 33250f5 |
| java | decimal128-java | 51.9 | 52.1–53.4 | ✓ | 55c1a3b |
| kotlin | decimal128-kotlin | 64.0 | 64.8–66.6 | ✓ | 946b823 |
| csharp | systemdecimal | 103.4 | 103.4–105.9 | ✓ | System.Decimal-.NET10.0.16 |
| c | libbid | 117.5 | 118.6–118.9 | ✓ | Intel-RDFP-20U4 |
| c | decnumber | 125.6 | 125.9–127.1 | ✓ | decNumber-3.68 |
| java | bigdecimal | 129.1 | 129.9–132.6 | ✓ | BigDecimal-JDK21.0.11 |
| kotlin | bigdecimal | 130.8 | 131.3–133.7 | ✓ | BigDecimal-JDK21.0.11 |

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
