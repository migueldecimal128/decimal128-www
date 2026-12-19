---
layout: default
permalink: /benchmarks.html
title: "Benchmarks — Decimal128"
description: "Performance benchmarks comparing Decimal128 against the IBM libdecnumber, Intel libbid, and Python libmpdec reference libraries."
heading: "Benchmarks"
---

Miguel has benchmarked his solution across the supported languages, measured
against the IBM (decQuad), Intel (libbid), and Python (libmpdec) reference
libraries and each language's idiomatic decimal type. The detailed results are
published **per language** — pick a language below for its realistic
financial-mix (P-fin) headline followed by the per-operation band tables (add,
subtract, multiply, divide, FMA), d128 vs the alternatives available to it, with
explicit ratios.

Three cross-cutting views complement the per-language pages:

- **[Port-Comparison Benchmark Results](benchmark/port-compare.html)** — each
  port's own d128 band shape on identical operands (all ports, no alternatives).
- **[Application Benchmarks (December 2026)](whitepapers/app-benchmarks-2026-12.html)** —
  seven decimal applications on Apple M3 Pro and Intel i7-8650U, d128 against
  libbid, decNumber and Go's built-in decimal128.
- **[Benchmark Key](benchmark/key.html)** — the shared legend: category codes,
  magnitude profiles, timing modes, and method.

Methodology and the operation-category taxonomy are in the
[Benchmark Matrix](whitepapers/benchmark-matrix.html).

<div class="lang-pills">
  <a href="#lang-c" class="lang-pill">C</a>
  <a href="#lang-csharp" class="lang-pill">C#</a>
  <a href="#lang-java" class="lang-pill">Java</a>
  <a href="#lang-kotlin" class="lang-pill">Kotlin KMP</a>
  <a href="#lang-swift" class="lang-pill">Swift</a>
  <a href="#lang-rust" class="lang-pill">Rust</a>
  <a href="#lang-go" class="lang-pill">Go</a>
  <a href="#lang-python" class="lang-pill">Python</a>
  <a href="#lang-zig" class="lang-pill">Zig</a>
</div>

<div class="heading-row" markdown="0">
  <h2>Per-language results</h2>
  <span class="heading-subtitle"><em>Click on each language below to see the benchmark results and ratio by operation.</em></span>
</div>

<div class="kb-results">

<details class="kb-entry" id="lang-c">
  <summary>C</summary>
  <div class="kb-entry-body" markdown="1">

[**C Benchmark Results →**](benchmark/vs-c.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** Each row is the ratio for that reference library on x86_64 (Intel i9-9880H): `ratio = libbid / Miguel`, `ratio = decQuad / Miguel`, or `ratio = mpdecimal / Miguel` (&gt; 1× ⇒ d128 faster).

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = libbid / Miguel | 6× | 5× | 1.7× – 18× | 0.9× – 2.8× |
| ratio = decQuad / Miguel | 8× | 14× | 2.0× – 21× | 2.2× – 9× |
| ratio = mpdecimal / Miguel | 7× | 6× | 1.2× – 12× | 2.5× – 14× |

  </div>
</details>

<details class="kb-entry" id="lang-csharp">
  <summary>C#</summary>
  <div class="kb-entry-body" markdown="1">

[**C# Benchmark Results →**](benchmark/vs-csharp.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** Each row is the ratio for that reference/idiom peer on x86_64 (Intel i9-9880H): `ratio = System.Decimal / Miguel` or `ratio = Decimal128 (.NET 11) / Miguel` (&gt; 1× ⇒ d128 faster). `System.Decimal` has no wide-product multiply band, so that cell is blank.

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = System.Decimal / Miguel | 0.9× | 0.7× | — | 0.6× – 5× |
| ratio = Decimal128 (.NET 11) / Miguel | 2.2× | 2.2× | 2.4× – 5× | 1.6× – 36× |

  </div>
</details>

<details class="kb-entry" id="lang-java">
  <summary>Java</summary>
  <div class="kb-entry-body" markdown="1">

[**Java Benchmark Results →**](benchmark/vs-java.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** The ratio for Java's idiom peer on x86_64 (Intel i9-9880H): `ratio = BigDecimal / Miguel` (&gt; 1× ⇒ d128 faster).

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = BigDecimal / Miguel | 5× | 4× | 3× | 2.0× – 54× |

  </div>
</details>

<details class="kb-entry" id="lang-kotlin">
  <summary>Kotlin KMP</summary>
  <div class="kb-entry-body" markdown="1">

[**Kotlin Benchmark Results →**](benchmark/vs-kotlin.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** The ratio for Kotlin's idiom peer on x86_64 (Intel i9-9880H): `ratio = BigDecimal / Miguel` (&gt; 1× ⇒ d128 faster).

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = BigDecimal / Miguel | 4× | 3× | 3× | 1.8× – 50× |

  </div>
</details>

<details class="kb-entry" id="lang-swift">
  <summary>Swift</summary>
  <div class="kb-entry-body" markdown="1">

[**Swift Benchmark Results →**](benchmark/vs-swift.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** The ratio for Swift's idiom peer on x86_64 (Intel i9-9880H): `ratio = Foundation.Decimal / Miguel` (&gt; 1× ⇒ d128 faster).

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = Foundation.Decimal / Miguel | 107× | 107× | 25× – 181× | 16× – 775× |

  </div>
</details>

<details class="kb-entry" id="lang-rust">
  <summary>Rust</summary>
  <div class="kb-entry-body" markdown="1">

[**Rust Benchmark Results →**](benchmark/vs-rust.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** Each row is the ratio for that reference/idiom peer on x86_64 (Intel i9-9880H): `ratio = rust_decimal / Miguel` or `ratio = libbid / Miguel` (&gt; 1× ⇒ d128 faster). `rust_decimal` has no wide-product multiply band (that falls back to libbid), and libbid isn't used for add/subtract/divide, so those cells are blank.

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = rust_decimal / Miguel | 2.1× | 1.9× | — | 0.6× – 5× |
| ratio = libbid / Miguel | — | — | 2.0× – 13× | — |

  </div>
</details>

<details class="kb-entry" id="lang-go">
  <summary>Go</summary>
  <div class="kb-entry-body" markdown="1">

[**Go Benchmark Results →**](benchmark/vs-go.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** Go has no in-language decimal peer and takes no libbid fallback, so there is no alternative to compute a ratio against.

  </div>
</details>

<details class="kb-entry" id="lang-python">
  <summary>Python</summary>
  <div class="kb-entry-body" markdown="1">

[**Python Benchmark Results →**](benchmark/vs-python.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** The ratio for Python's idiom peer on x86_64 (Intel i9-9880H): `ratio = decimal.Decimal / Miguel` (&gt; 1× ⇒ d128 faster).

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = decimal.Decimal / Miguel | 3× | 2.9× | 1.9× – 3× | 1.8× – 4× |

  </div>
</details>

<details class="kb-entry" id="lang-zig">
  <summary>Zig</summary>
  <div class="kb-entry-body" markdown="1">

[**Zig Benchmark Results →**](benchmark/vs-zig.html) — FinMix headline, then add / subtract / multiply / divide / FMA band tables (arm64 + x86_64), with ratios.

**Ratio by Operation.** The ratio for Zig's reference library on x86_64 (Intel i9-9880H): `ratio = libbid / Miguel` (&gt; 1× ⇒ d128 faster). Zig has no in-language decimal peer.

| | Add | Subtract | Multiply | Divide |
|---|---|---|---|---|
| ratio = libbid / Miguel | 4× | 3× | 2.1× – 8× | 0.8× – 1.6× |

  </div>
</details>

</div>

<script>
document.querySelectorAll('.lang-pill').forEach(function (link) {
  link.addEventListener('click', function (e) {
    var target = document.querySelector(link.getAttribute('href'));
    if (target && target.tagName === 'DETAILS') {
      e.preventDefault();
      target.open = true;
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      history.pushState(null, '', link.getAttribute('href'));
    }
  });
});
</script>
