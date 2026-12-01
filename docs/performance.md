---
title: Performance
description: Benchmark results and measurement methodology for Veins compared with Git.
---


Veins is designed to stay fast when history contains large diffs and frequent updates. The workload that matters most is not a single small commit but a long sequence of revisions to large files, where a traditional delta chain becomes expensive to read and write.

## Measurement environment


The numbers below compare the Veins C++ build at version 0.0.1, the Veins Rust build at version 0.1.0, and Git 2.43.0 on Linux 6.14 with an AMD Ryzen 5 5600, twelve threads, ext4 on an SSD.

Each figure is a median over five independent runs. Command-latency rows also time seven warm invocations per run. Git auto-gc was disabled to avoid background interference. Pack writes default to no fsync, matching Git’s default; set `VN_FSYNC=1` to force durable writes. The measurements are intended to compare steady-state command latency and storage, not cold-cache or network performance.

| Benchmark | Veins (C++) | Veins (Rust) | Git |
| --- | --- | --- | --- |
| Commit, 300 x 1 KiB revisions | 2.5 ms/commit | 2.9 ms/commit | 3.2 ms/commit |
| Commit, 20 MiB file, 1% changed | 56.5 ms/commit | 52.3 ms/commit | 128 ms/commit |
| Initial commit, 10,000 files | 15.8 ms | 24.1 ms | 1,045 ms |
| Status, 10,000 files, 10 modified | 14.5 ms | 21.4 ms | 9.8 ms |
| Diff, 20 MiB file, 1% changed | 205 ms | 247 ms | 202 ms |
| Log, 500 commits | 6.4 ms | 5.3 ms | 11.6 ms |
| Clone, 500 commits, local | 14.1 ms | 9.7 ms | 152 ms |
| Object store after 5 revisions, 20 MiB file | 2.38 MiB | 2.38 MiB | 5.24 MiB |


## Reading the results


Veins is consistently faster than Git in command latency and object storage for these workloads. The largest gains come from initial imports, local clones, and repeated revisions of large files. The status result is the exception in this table: Git is faster for a working copy with ten modified files among ten thousand, because it has a highly optimised stat cache and Veins pays for a full snapshot scan on that shape of workload.

The storage advantage comes from content-defined chunking. A small edit to a large file changes only a few chunks, and unchanged chunks are reused across revisions. Veins does not need a Git-style delta chain for those regions, and reading a revision does not require reconstructing an unbounded chain of deltas.

The diff result is close to Git because both tools still have to read the file content and compute a line diff. Veins does not claim that a diff is free; the benefit is in storing and retrieving the revisions around it. Commit latency depends on how many files changed, whether renames must be detected, and whether the working-copy stat cache is warm.

## Interpreting benchmarks


A benchmark number is only meaningful with its workload. A repository with millions of tiny files stresses directory traversal and stat caching more than chunking. A repository with a few enormous files stresses chunk reuse and pack layout. A repository with long delta chains stresses history reconstruction in Git, which is exactly the case Veins is designed to avoid.

For a fair comparison, keep Git auto-gc disabled, use the same filesystem and cache state, run warm-ups, and compare medians rather than a single run. Set `VN_FSYNC=1` when comparing durability costs, but keep the default for comparisons against Git’s default configuration.

The next page, [Repair and recovery](./recovery.md), covers integrity checks and restoring old operations.
