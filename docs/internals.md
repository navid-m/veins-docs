---
title: Repository internals
description: The .veins directory layout, object model, packs, operation log, working-copy files, and Git mirror.
---


A Veins repository is self-contained. Everything needed to read history, check out files, undo operations, and talk to remotes lives under the `.veins` directory. The format marker is a plain text file, local configuration is separate from tracked content, and the object store contains only immutable packs.

## Directory layout


The top-level layout is stable and small. Tracked project files sit beside `.veins`, never inside it.

```text
.veins/
  format               format marker: "veins-store 1"
  config               local configuration, never tracked
  access               server access policy, when served
  lock                 advisory lock for pack maintenance
  store/
    packs/             pack-<hex>.vpack and pack-<hex>.vidx
    tmp/               in-progress pack writes
  op_heads/            one file per current operation head
  working-copy/        stat cache and conflict bookkeeping
  resolutions/         recorded conflict resolutions
  git/                 bare Git mirror
  git-map/             Veins-to-Git object mappings
```


The `.veins/format` file identifies the storage format. A binary refuses to open an incompatible format instead of guessing. The `.veins/config` file is local and is not part of commit history. The `op_heads` directory contains one empty file per current operation head; the file name is the operation ID.

## Object identity


Every object is named by a BLAKE3 digest over a domain separator, a type byte, and a canonical body. The type byte distinguishes chunks, blobs, trees, commits, conflicts, operations, and views. Equal content with the same type always has the same ID, so deduplication is automatic.

Object bodies use deterministic binary encodings: little-endian fixed-width integers, minimal unsigned LEB128 variable integers, length-prefixed byte strings, sorted tree entries, and strict limits. A reader verifies the hash of every decoded object against the ID used to look it up. A mismatch is a hard error.

## Chunks, blobs, and trees


Files larger than sixteen kibibytes are split with content-defined chunking using fixed FastCDC parameters. Chunk boundaries depend only on file content, so an edit resynchronizes quickly and unchanged regions keep their chunk IDs across revisions. A file records its chunks in a manifest. Small manifests are leaves; larger files build interior nodes over child manifests so lookup remains bounded.

A tree body is a sorted list of entries. Each entry has a name, a kind, and a target object ID. Kinds cover regular files, executable files, symlinks, subtrees, Git submodules, and conflict values. Names are byte strings sorted in ascending bytewise order. Empty directories are not representable and are not tracked.

A conflict object stores additions and removals rather than text. The number of additions is one greater than the number of removals, and equal terms are cancelled before the object is stored. A tree entry of kind conflict points at that object. Conflict entries can appear at any level of a tree, which is why a single merge can produce a mixture of clean files and unresolved values.

## Commits, operations, and views


A commit records its parents, root tree, sixteen-byte change identifier, author and committer signatures, message, rename state, rename records, and extra headers. Extra headers preserve imported Git metadata such as encoding and signatures. The change identifier is random for a new Veins change and is copied when the change is amended, rebased, or squashed.

An operation records its parent operations, a view, start and end times, host and user information, a description, and tags. A view records visible heads, bookmarks, tags, remote-tracking refs, and working copies. The operation log is an append-only DAG under `op_heads/`. A state-changing command writes new objects, advances the operation head, and records exactly one operation. An operation that only snapshots the working copy is tagged `snapshot`; a snapshot with no change does not create an operation.

Concurrent commands can produce more than one operation head. The next command merges the views with the same three-way algebra used for file conflicts, and bookmarks may become conflicted as a result. No global lock is required for ordinary correctness.

## Packs and indexes


Veins has no loose object format. A new object is written into a pack in `store/tmp/`, flushed and renamed into `store/packs/`, and accompanied by an index. A pack contains a magic marker, a version, the object count, packed records, and a trailer hash. Each record carries the object ID, type byte, compression mode, raw length, stored length, and stored bytes.

Compression mode zero means uncompressed, one means zstd, and two means a zstd delta against an earlier record in the same pack. Delta chains are bounded; readers enforce a safety limit, and writers keep chains shallow. The index contains a fanout table, sorted IDs, pack offsets, and both the pack trailer hash and its own hash. Lookup is a fanout jump followed by binary search over a memory-mapped index.

A pack without an index is ignored. Writing the index is the commit point for the pack. Every read verifies the decoded body against the object ID. Repacking writes a new pack and index before deleting the old packs, so an interrupted repack leaves the repository usable.

## Promised objects


A lazy clone records a promisor remote and may omit file chunks. Commit, tree, blob-manifest, and conflict objects are present locally; chunks and some manifest nodes may be promised. Reading an absent promised chunk triggers a fetch from the promisor and stores the fetched chunk in a new pack. If the promisor is unreachable, the read fails with an error naming the missing object and remote.

## The working copy


The working copy has its own directory under `.veins/working-copy/`. The stat cache records path, size, modification time, inode, kind, executable bit, and content ID. A file whose stat data is unchanged is not re-read. Files modified within a racy timestamp window are re-verified by content.

Conflict bookkeeping stores draft edits made while a path is conflicted. Sidecars such as `.base`, `.ours`, and `.theirs` are working-copy materialization only; they are never snapshotted as tracked files. Checkout validates every path component, refuses to follow symlinks that escape the working copy, creates files with bounded memory use, and writes independent files in parallel.

Ignore rules are read from `.vnexclude` and, by default, `.gitignore`. Attribute rules are read from `.vnattribs`, and merge policies from `.vnmergedata`. Only the owner execute bit is tracked; line endings are normalized in the store when an `eol` attribute is present.

## Resolutions and the Git mirror


Resolution memory lives in `.veins/resolutions/`. Each file is named by the hash of the simplified conflict body and contains the resolved blob ID. When an identical conflict appears during a merge or rebase, the recorded resolution is applied automatically.

The Git bridge keeps a bare Git repository in `.veins/git` and mapping tables in `.veins/git-map/`. The mapping records Veins commit, tree, and blob IDs against Git SHA-1s, plus raw Git object bytes for commits and trees that cannot be reconstructed canonically. Imported history may use lazy Git-backed blobs; `vn git materialize` replaces them with ordinary Veins chunks. Deleting the Git mirror while lazy references remain makes those blobs unavailable.

## Access policy on a server


A served repository reads `.veins/access`. The file is text with one directive per line. It lists public keys with the `read` or `write` role and can enable anonymous reads. Duplicate keys, unknown roles, malformed keys, or unknown directives make the server refuse to serve the repository rather than applying a partial policy. Access policy is read from the server filesystem only; no native protocol request can change it.

## Limits and canonical form


The format enforces limits on chunk size, manifest fanout, tree entries, name and path length, conflict terms, commit message size, and object body size. A decoder rejects non-minimal encodings, unsorted or duplicate entries, invalid conflict shapes, and trailing bytes. These rules ensure that two implementations produce the same object ID for the same content and that a malformed pack cannot hide extra data.

The next page, [Performance](./performance.md), collects benchmark results against Git.
