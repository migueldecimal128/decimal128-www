---
layout: default
permalink: /whitepapers/mongodb-preliminary.html
title: "decimal128-c-libbid in MongoDB: Preliminary Server Benchmarks"
description: "MongoDB server query timings with Intel libbid and with decimal128-c-libbid as a drop-in replacement, on arm64 and amd64, plus two small MongoDB-side experiments."
heading: "decimal128-c-libbid in MongoDB (Preliminary Server Benchmarks)"
---

<div class="whitepaper" markdown="1">

*Preliminary results.*

<div class="whitepaper-abstract" markdown="1">

**Abstract.** MongoDB stores and computes `Decimal128` values with Intel's decimal floating-point library (libbid). decimal128-c-libbid is a drop-in replacement for libbid: the same functions, signatures and results. Linked into an unmodified MongoDB server, it runs 20 decimal queries over 1,000,000 documents up to 67% faster than libbid on Apple arm64 and up to 61% faster on Intel amd64, with identical query results. One query, `$sin`, is much slower. Two further experiments change MongoDB itself: a per-thread cache for the 16-byte heap blocks that hold decimal results in the query engine, which saves up to a further 19% on arithmetic queries, and a one-pass decimal-to-text formatter, which saves 5% on a text-conversion query on arm64 and is within noise on amd64.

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
| sum | 113.7 | 105.7 (−7%) | 93.8 (−17%) | 104.8 (−8%) | 93.0 (−18%) |
| avg by group | 148.8 | 138.3 (−7%) | 128.2 (−14%) | 137.8 (−7%) | 128.4 (−14%) |
| mul_add | 283.0 | 241.1 (−15%) | 210.2 (−26%) | 241.3 (−15%) | 211.2 (−25%) |
| invoice chain | 483.6 | 391.7 (−19%) | 329.7 (−32%) | 387.8 (−20%) | 338.7 (−30%) |
| divide | 247.8 | 193.4 (−22%) | 177.0 (−29%) | 193.6 (−22%) | 176.5 (−29%) |
| $round | 294.3 | 257.6 (−12%) | 227.4 (−23%) | 257.9 (−12%) | 226.7 (−23%) |
| trunc + mod | 469.5 | 404.7 (−14%) | 354.9 (−24%) | 401.6 (−14%) | 359.1 (−24%) |
| compare filter | 192.9 | 170.5 (−12%) | 158.4 (−18%) | 169.6 (−12%) | 159.1 (−18%) |
| $sqrt | 286.3 | 229.4 (−20%) | 211.4 (−26%) | 230.2 (−20%) | 211.9 (−26%) |
| $ln | 432.0 | 293.6 (−32%) | 270.8 (−37%) | 292.3 (−32%) | 275.0 (−36%) |
| $log10 | 446.0 | 300.1 (−33%) | 278.5 (−38%) | 299.3 (−33%) | 282.4 (−37%) |
| $exp | 467.0 | 288.1 (−38%) | 255.1 (−45%) | 285.5 (−39%) | 260.3 (−44%) |
| $pow | 785.1 | 261.8 (−67%) | 229.1 (−71%) | 261.7 (−67%) | 229.2 (−71%) |
| compound interest | 990.5 | 420.5 (−58%) | 365.6 (−63%) | 417.2 (−58%) | 366.9 (−63%) |
| $sin | 372.5 | 10542.8 (+2731%) | 10547.1 (+2732%) | 10625.8 (+2753%) | 10468.3 (+2711%) |
| sort top 10 | 218.0 | 214.5 (−2%) | 212.7 (−2%) | 211.6 (−3%) | 212.7 (−2%) |
| $toString | 640.4 | 601.6 (−6%) | 603.6 (−6%) | 570.0 (−11%) | 571.4 (−11%) |
| $toDouble | 505.8 | 434.0 (−14%) | 431.6 (−15%) | 432.9 (−14%) | 433.1 (−14%) |
| index build | 661.4 | 663.9 (0%) | 650.8 (−2%) | 661.9 (0%) | 652.7 (−1%) |
| index range | 336.5 | 339.0 (+1%) | 338.9 (+1%) | 340.2 (+1%) | 338.5 (+1%) |
| control: double sum | 92.2 | 91.1 (−1%) | 91.1 (−1%) | 92.0 (0%) | 90.2 (−2%) |
| control: double mul_add | 201.8 | 203.6 (+1%) | 201.4 (0%) | 201.6 (0%) | 203.8 (+1%) |

### amd64: Intel Core i7-8650U, Linux (tcmalloc)

| Query | Intel libbid (MongoDB today) | Ours | Ours + malloc cache | Ours + toString | Ours + cache + toString |
|---|---|---|---|---|---|
| sum | 288.1 | 291.1 (+1%) | 257.7 (−11%) | 269.2 (−7%) | 258.0 (−10%) |
| avg by group | 373.9 | 390.5 (+4%) | 339.5 (−9%) | 360.6 (−4%) | 358.1 (−4%) |
| mul_add | 594.6 | 548.4 (−8%) | 474.4 (−20%) | 539.8 (−9%) | 488.5 (−18%) |
| invoice chain | 1008.0 | 827.9 (−18%) | 673.4 (−33%) | 812.3 (−19%) | 731.2 (−27%) |
| divide | 584.9 | 500.8 (−14%) | 455.7 (−22%) | 498.0 (−15%) | 476.8 (−18%) |
| $round | 732.0 | 634.7 (−13%) | 558.9 (−24%) | 617.4 (−16%) | 554.3 (−24%) |
| trunc + mod | 1180.7 | 970.0 (−18%) | 846.5 (−28%) | 940.4 (−20%) | 844.6 (−28%) |
| compare filter | 445.8 | 421.7 (−5%) | 407.8 (−9%) | 424.0 (−5%) | 413.7 (−7%) |
| $sqrt | 657.4 | 542.3 (−18%) | 478.2 (−27%) | 525.0 (−20%) | 499.2 (−24%) |
| $ln | 810.8 | 639.2 (−21%) | 579.0 (−29%) | 625.6 (−23%) | 591.1 (−27%) |
| $log10 | 840.2 | 656.0 (−22%) | 592.8 (−29%) | 643.8 (−23%) | 610.0 (−27%) |
| $exp | 927.4 | 632.5 (−32%) | 551.5 (−41%) | 616.3 (−34%) | 567.8 (−39%) |
| $pow | 1701.3 | 658.5 (−61%) | 590.1 (−65%) | 643.8 (−62%) | 609.8 (−64%) |
| compound interest | 2204.4 | 986.4 (−55%) | 861.0 (−61%) | 966.0 (−56%) | 896.1 (−59%) |
| $sin | 738.8 | 21567.8 (+2819%) | 21513.1 (+2812%) | 21487.3 (+2808%) | 21331.2 (+2787%) |
| sort top 10 | 529.5 | 489.9 (−7%) | 492.5 (−7%) | 530.1 (0%) | 497.7 (−6%) |
| $toString | 1515.2 | 1292.7 (−15%) | 1273.0 (−16%) | 1277.3 (−16%) | 1294.8 (−15%) |
| $toDouble | 1148.0 | 1025.2 (−11%) | 1024.6 (−11%) | 1036.2 (−10%) | 1051.6 (−8%) |
| index build | 1823.2 | 1777.8 (−2%) | 1742.0 (−4%) | 1822.9 (0%) | 1846.7 (+1%) |
| index range | 1108.2 | 1132.9 (+2%) | 1137.1 (+3%) | 1122.8 (+1%) | 1133.7 (+2%) |
| control: double sum | 255.8 | 269.9 (+6%) | 261.7 (+2%) | 259.5 (+1%) | 266.9 (+4%) |
| control: double mul_add | 425.6 | 468.7 (+10%) | 449.4 (+6%) | 465.9 (+9%) | 463.9 (+9%) |

### Reading the tables

- The two control queries use doubles and no decimal code. Their spread shows the measurement noise: about ±1% on arm64 and up to 10% on amd64, where code placement from relinking moves timings by several percent.
- `$sin` is the one query where decimal128-c-libbid is much slower than Intel libbid, about 28 times.
- The sort, index and conversion queries spend most of their time outside decimal arithmetic, so a faster library moves them little.

### Decimal against double

The two control queries have the same shape as two decimal queries and read the same documents, using the double fields `x` and `y` instead of the decimal fields `a` and `b`. Comparing them shows what decimal arithmetic adds to a query, over and above scanning, reading BSON and running the query engine. Times are from the tables above; the percentage is the overhead over the double query.

**sum**

| | Double | Intel libbid | Ours | Ours + malloc cache |
|---|---|---|---|---|
| arm64 | 92.2 | 113.7 (+23%) | 105.7 (+15%) | 93.8 (+2%) |
| amd64 | 255.8 | 288.1 (+13%) | 291.1 (+14%) | 257.7 (+1%) |

**mul_add** (a·b + a)

| | Double | Intel libbid | Ours | Ours + malloc cache |
|---|---|---|---|---|
| arm64 | 201.8 | 283.0 (+40%) | 241.1 (+19%) | 210.2 (+4%) |
| amd64 | 425.6 | 594.6 (+40%) | 548.4 (+29%) | 474.4 (+11%) |

With Intel libbid, decimal arithmetic adds 13–40% to these queries; with decimal128-c-libbid, 14–29%. With the malloc cache as well, it adds 1–11%. Once the per-result allocation is gone, these decimal queries run within about 10% of their double counterparts, and the rest of the query, not the decimal arithmetic, sets their speed.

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
