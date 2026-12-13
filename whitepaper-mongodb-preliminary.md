---
layout: default
permalink: /whitepapers/mongodb-preliminary.html
title: "decimal128-c-libbid in MongoDB: Preliminary Server Benchmarks"
description: "MongoDB server query timings with Intel libbid and with decimal128-c-libbid as a drop-in replacement, on arm64 and amd64, plus two small MongoDB-side experiments."
heading: "decimal128-c-libbid in MongoDB (Preliminary Server Benchmarks)"
---

<div class="whitepaper" markdown="1">

*Preliminary results. Columns marked — have not been measured yet.*

<div class="whitepaper-abstract" markdown="1">

**Abstract.** MongoDB stores and computes `Decimal128` values with Intel's decimal floating-point library (libbid). decimal128-c-libbid is a drop-in replacement for libbid: the same functions, signatures and results. Linked into an unmodified MongoDB server, it runs 20 decimal queries over 1,000,000 documents up to 67% faster than libbid on Apple arm64 and up to 63% faster on Intel amd64, with identical query results. One query, `$sin`, is much slower. Two further experiments change MongoDB itself: a per-thread cache for the 16-byte heap blocks that hold decimal results in the query engine, which saves up to a further 22% on arithmetic queries, and a one-pass decimal-to-text formatter, which saves 6% on a text-conversion query on arm64 and is within noise on amd64.

</div>

---

## 1. What was measured

Each server was the same MongoDB source tree, built the same way, differing only in the decimal library it links, or in one small MongoDB change:

| Column | Decimal library | MongoDB source |
|---|---|---|
| **Intel libbid (MongoDB today)** | Intel libbid, as vendored in MongoDB (`IntelRDFPMathLib20U1`) | unmodified |
| **Ours** | decimal128-c-libbid | unmodified |
| **Ours + malloc cache** | decimal128-c-libbid | per-thread cache of 16-byte decimal blocks in the query engine (§4.1) |
| **Ours + toString** | decimal128-c-libbid | one-pass decimal-to-text formatter (§4.2) |
| **Ours + cache + toString** | decimal128-c-libbid | both changes |

Every server returned the same answers to every query.

## 2. Results

Times are milliseconds: for each server, the median of 7 repetitions of a query, averaged over 2 runs, with the servers alternated within one session. Percentages are relative to Intel libbid. Lower is better.

### arm64: Apple M3 Pro, macOS

| Query | Intel libbid (MongoDB today) | Ours | Ours + malloc cache | Ours + toString | Ours + cache + toString |
|---|---|---|---|---|---|
| sum | 113.2 | 104.7 (−8%) | 94.3 (−17%) | 104.4 (−9%) | — |
| avg by group | 151.0 | 137.9 (−9%) | 129.7 (−14%) | 138.6 (−8%) | — |
| mul_add | 286.3 | 241.7 (−16%) | 212.2 (−26%) | 247.8 (−13%) | — |
| invoice chain | 497.4 | 396.1 (−20%) | 344.2 (−31%) | 399.2 (−20%) | — |
| divide | 254.5 | 194.1 (−24%) | 177.7 (−30%) | 194.5 (−24%) | — |
| $round | 296.9 | 258.5 (−13%) | 227.4 (−23%) | 259.4 (−12%) | — |
| trunc + mod | 482.2 | 406.5 (−16%) | 359.8 (−25%) | 408.5 (−15%) | — |
| compare filter | 196.1 | 170.4 (−13%) | 158.2 (−19%) | 170.4 (−12%) | — |
| $sqrt | 289.2 | 232.4 (−20%) | 213.6 (−26%) | 233.1 (−20%) | — |
| $ln | 432.9 | 298.8 (−31%) | 275.8 (−36%) | 298.4 (−31%) | — |
| $log10 | 447.8 | 306.4 (−32%) | 283.5 (−37%) | 306.9 (−32%) | — |
| $exp | 468.0 | 293.2 (−37%) | 260.2 (−44%) | 294.1 (−37%) | — |
| $pow | 789.3 | 262.4 (−67%) | 229.6 (−71%) | 259.1 (−67%) | — |
| compound interest | 1000.8 | 420.7 (−58%) | 368.4 (−63%) | 417.7 (−58%) | — |
| $sin | 378.5 | 10642.0 (+2712%) | 10595.6 (+2699%) | 10828.8 (+2750%) | — |
| sort top 10 | 214.3 | 212.7 (−1%) | 213.6 (0%) | 213.6 (−1%) | — |
| $toString | 644.9 | 602.4 (−7%) | 603.2 (−6%) | 574.3 (−11%) | — |
| $toDouble | 506.3 | 433.6 (−14%) | 432.1 (−15%) | 433.3 (−15%) | — |
| index build | 678.2 | 688.9 (+2%) | 668.7 (−1%) | 695.4 (+1%) | — |
| index range | 344.9 | 346.0 (0%) | 341.8 (−1%) | 347.4 (0%) | — |
| control: double sum | 90.9 | 91.4 (+1%) | 90.7 (0%) | 91.7 (0%) | — |
| control: double mul_add | 205.3 | 205.0 (0%) | 204.1 (−1%) | 204.0 (0%) | — |

### amd64: Intel Core i7-8650U, Linux (tcmalloc)

| Query | Intel libbid (MongoDB today) | Ours | Ours + malloc cache | Ours + toString | Ours + cache + toString |
|---|---|---|---|---|---|
| sum | 295.0 | 294.5 (0%) | 265.0 (−10%) | — | 254.6 (−14%) |
| avg by group | 374.7 | 389.9 (+4%) | 344.3 (−8%) | — | 354.4 (−5%) |
| mul_add | 599.8 | 557.6 (−7%) | 465.9 (−22%) | — | 490.8 (−18%) |
| invoice chain | 1004.9 | 872.6 (−13%) | 676.4 (−33%) | — | 712.1 (−29%) |
| divide | 584.8 | 513.6 (−12%) | 457.1 (−22%) | — | 457.9 (−22%) |
| $round | 744.9 | 639.5 (−14%) | 570.5 (−23%) | — | 566.4 (−24%) |
| trunc + mod | 1205.6 | 985.9 (−18%) | 861.7 (−29%) | — | 861.2 (−29%) |
| compare filter | 451.3 | 435.4 (−4%) | 437.5 (−3%) | — | 411.5 (−9%) |
| $sqrt | 664.8 | 538.5 (−19%) | 500.6 (−25%) | — | 500.1 (−25%) |
| $ln | 822.7 | 630.3 (−23%) | 578.1 (−30%) | — | 585.7 (−29%) |
| $log10 | 854.9 | 648.4 (−24%) | 593.0 (−31%) | — | 602.6 (−30%) |
| $exp | 930.7 | 623.2 (−33%) | 547.2 (−41%) | — | 565.7 (−39%) |
| $pow | 1723.2 | 642.4 (−63%) | 580.5 (−66%) | — | 619.5 (−64%) |
| compound interest | 2223.4 | 987.4 (−56%) | 856.4 (−61%) | — | 897.2 (−60%) |
| $sin | 751.8 | 21539.8 (+2765%) | 21501.7 (+2760%) | — | 21362.5 (+2742%) |
| sort top 10 | 519.6 | 490.6 (−6%) | 500.3 (−4%) | — | 500.3 (−4%) |
| $toString | 1514.4 | 1296.4 (−14%) | 1273.2 (−16%) | — | 1274.9 (−16%) |
| $toDouble | 1149.5 | 1024.5 (−11%) | 1015.4 (−12%) | — | 1074.9 (−6%) |
| index build | 1873.2 | 1777.6 (−5%) | 1764.3 (−6%) | — | 1776.5 (−5%) |
| index range | 1140.7 | 1109.3 (−3%) | 1138.3 (0%) | — | 1124.1 (−1%) |
| control: double sum | 258.0 | 268.3 (+4%) | 270.9 (+5%) | — | 257.6 (0%) |
| control: double mul_add | 433.7 | 462.6 (+7%) | 445.3 (+3%) | — | 457.7 (+6%) |

### Reading the tables

- The two control queries use doubles and no decimal code. Their spread shows the measurement noise: about ±1% on arm64 and up to ±7% on amd64, where code placement from relinking moves timings by several percent.
- On arm64 the **Ours + toString** column comes from a separate session and is compared with that session's own Intel libbid runs.
- `$sin` is the one query where decimal128-c-libbid is much slower than Intel libbid, about 28 times.
- The sort, index and conversion queries spend most of their time outside decimal arithmetic, so a faster library moves them little.

## 3. The queries

The collection has 1,000,000 documents. Each holds three `Decimal128` fields, a group key and two doubles, generated from a fixed random seed:

| Field | Meaning | Values |
|---|---|---|
| `a` | price | 0.01 to 100000.00, 2 decimal places |
| `b` | quantity | 0.001 to 100.000, 3 decimal places |
| `r` | rate | 0.000001 to 0.099999, 6 decimal places |
| `g` | group key | integer 0 to 999 |
| `x`, `y` | doubles | `a` and `b` as doubles (control queries) |

Most queries total an expression over the whole collection:

```
SUM(expr) = [{"$group": {"_id": null, "v": {"$sum": expr}}}]
```

| Query | Pipeline |
|---|---|
| control: double sum | `SUM("$x")` |
| control: double mul_add | `SUM({"$add": [{"$multiply": ["$x", "$y"]}, "$x"]})` |
| sum | `SUM("$a")` |
| avg by group | `[{"$group": {"_id": "$g", "v": {"$avg": "$a"}}}, {"$sort": {"_id": 1}}]` |
| mul_add | `SUM({"$add": [{"$multiply": ["$a", "$b"]}, "$a"]})` |
| invoice chain | `SUM({"$multiply": [{"$add": [{"$multiply": ["$a", "$b"]}, {"$multiply": ["$a", "$r"]}]}, {"$subtract": [1, "$r"]}]})` |
| divide | `SUM({"$divide": ["$a", "$b"]})` |
| $round | `SUM({"$round": [{"$multiply": ["$a", "$r"]}, 2]})` |
| trunc + mod | `SUM({"$add": [{"$trunc": [{"$divide": ["$a", "$b"]}, 0]}, {"$mod": ["$a", "$b"]}]})` |
| compare filter | `[{"$match": {"$expr": {"$gt": [{"$multiply": ["$a", "$b"]}, 50000]}}}, {"$count": "n"}]` |
| $sqrt | `SUM({"$sqrt": "$a"})` |
| $ln | `SUM({"$ln": "$a"})` |
| $log10 | `SUM({"$log10": "$a"})` |
| $exp | `SUM({"$exp": {"$multiply": ["$r", 100]}})` |
| $pow | `SUM({"$pow": [{"$add": [1, "$r"]}, 12]})` |
| compound interest | `SUM({"$multiply": ["$a", {"$pow": [{"$add": [1, {"$divide": ["$r", 12]}]}, 360]}]})` |
| $sin | `SUM({"$sin": "$r"})` |
| sort top 10 | `[{"$sort": {"a": -1, "_id": 1}}, {"$limit": 10}, {"$project": {"a": 1}}]` |
| $toString | `[{"$project": {"t": {"$toString": {"$multiply": ["$a", "$r"]}}}}, {"$group": {"_id": null, "n": {"$sum": {"$strLenCP": "$t"}}}}]` |
| $toDouble | `SUM({"$toDouble": {"$divide": ["$a", "$b"]}})` |
| index build | `createIndex({"a": 1})`, timed once |
| index range | 2,000 `countDocuments({"a": {"$gte": lo, "$lt": hi}})` with random ranges 50.00 wide, timed together |

Constants in the pipelines (1, 12, 100, 360, 50000) are `Decimal128` values.

## 4. The MongoDB changes

### 4.1 Malloc cache

MongoDB's query engine passes each value as a type tag and one 64-bit word. A `Decimal128` does not fit in 64 bits, so every decimal result, including each intermediate result and each update of a running `$sum`, is copied into a new 16-byte heap block, freed when the value is released. The change keeps released blocks in a per-thread list, capped at 256 blocks, and reuses them. It is about 30 lines in the query engine's value code and leaves the decimal code untouched; Intel libbid would gain from it equally. It holds up with tcmalloc, the allocator MongoDB links on Linux, not only with the macOS system allocator.

### 4.2 One-pass toString

libbid has a single text conversion, which always writes a sign, the coefficient digits and an exponent (`+10522E-3`). MongoDB needs the GDAS to-scientific-string form (`10.522`), so it parses libbid's output back and formats it again. The change replaces the finite-value path of `Decimal128::toString()` with a one-pass formatter ported from decimal128-c, which reads the coefficient and exponent directly from the BID encoding and writes digits eight at a time for coefficients below 2<sup>64</sup>. It produces the same text as the current code on 20 million test values, and formats about twice as fast in isolation (arm64: 28.6 to 11.4 ns; amd64: 52.9 to 26.5 ns). It no longer calls libbid, so it is independent of the library.

## 5. Setup

| | arm64 | amd64 |
|---|---|---|
| CPU | Apple M3 Pro | Intel Core i7-8650U, 4 cores, 8 threads |
| Memory | 36 GB | 16 GB |
| OS | macOS 26.6 | Ubuntu 26.04.1, Linux 7.0 |
| Allocator | macOS system allocator | tcmalloc (linked by MongoDB) |

- MongoDB: development branch at commit `aa44ae4` (version 9.1.0), built with Bazel `--config=opt`. This is an optimized build, but not MongoDB's release build, which adds profile-guided optimization and link-time optimization.
- decimal128-c-libbid: commit `7180e91`, in libbid's default configuration (arguments by value, rounding direction and status flags passed explicitly).
- Server: one `mongod`, WiredTiger cache 4 GB, so the whole collection is in memory; one client on the same machine, one query at a time.

## 6. Limits of these results

These are decimal-heavy analytics queries: each scans the whole collection and does decimal arithmetic on every document. They show what the decimal library and the decimal paths can change, not what a typical MongoDB application would see. Typical traffic is mostly indexed reads and writes, where decimals are stored and returned and the time goes to BSON, the network, indexes and storage. Not covered yet: concurrent clients, updates such as `$inc` on a decimal field, data larger than memory, and a full sort on a decimal field.

</div>
