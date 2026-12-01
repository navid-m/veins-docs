---
title: Repair and recovery
description: Undo operations, restore files, check integrity, repack storage, and recover interrupted work.
---


Veins keeps enough information to recover from interrupted commands and surprising operations. The first tool to reach for is `vn undo`, which records an operation that restores the previous view. For older states, inspect the operation log with `vn op log` and restore a specific operation with `vn op restore` or `vn op revert`.

```sh
vn undo
vn op log
vn op restore <op-id>
vn op revert <op-id>
```


`vn op restore` makes the current view equal to the view of the selected operation. `vn op revert` applies the inverse effect of that operation. Both create new operations, so recovery is itself undoable. The operation log is append-only and commit objects are never rewritten by undo. A restored view can always find its objects until garbage collection expires the operation that references them.

## Restoring files and trees


`vn rst <path>...` restores selected files, directories, or globs from the working copy’s parent. `-r` selects another revision. It writes only matching paths, snapshots the result, and leaves unrelated edits alone. This is the safest recovery tool for an accidentally deleted file.

```sh
vn rst docs/
vn rst poems/first.adoc
vn rst src/ -r v1.0
```


`vn revert <rev>` replaces the whole working-copy tree with a revision. It is broader than `vn rst` and is appropriate when the entire working tree should return to an older state. Untracked files are never added. `vn co <rev>` checks out a revision and changes the working-copy position, which is useful for inspecting old work but also changes the current bookmark or detaches it.

## Recovering interrupted work


The working copy is snapshotted before each state-changing command, so files that exist on disk are not silently lost when a command fails. If a checkout was interrupted, rerun the command or rebuild the affected working copy with `vn co` or `vn revert`. If a command reports a missing chunk from a lazy clone, check that the promisor remote is reachable and run the command again; fetched chunks are stored in a new pack and become local.

The stat cache under `.veins/working_copy/` is rebuildable. If status or checkout reports stale or inconsistent file information, remove or ignore the cache and rerun the command. A cache miss only costs a re-read; it does not affect stored history. A checkout that encounters a symlink or directory collision reports the path before modifying the working tree.

## Checking integrity


`vn fsck` verifies the format marker, packs, indexes, objects, referential integrity, the operation log chain, and the Git mapping where present. Add `-verbose` for detail. It reports errors and warnings with the path or object involved, and a clean repository prints a confirmation. It is safe to run at any time and does not modify history.

```sh
vn fsck
vn fsck -verbose
vn fsck /path/to/repository
```


Every object read from the store is verified against its BLAKE3 identifier. A mismatch is a hard error rather than a silent fallback. Promised objects from a lazy clone are treated as expected absences; they become errors only when the promisor is required and unreachable.

## Compacting storage


`vn repack` rewrites packs into a single delta-compressed pack. The `gc` alias is available for convenience. Use `-level` to choose a zstd level between one and nineteen, and `-verbose` to print the size change. Repacking is useful after a large rewrite or a long period of incremental work.

```sh
vn repack
vn repack -level:12 -verbose
vn gc
```


Repacking writes the new pack and index before deleting the old packs, so an interrupted repack leaves the repository usable. It preserves every object and does not expire operations. Promised-object records are retained. A repository with many small packs benefits most; a repository with one compact pack may see little change.

## Recovering conflicts


A conflicted working copy can be inspected with `vn xs`, and each path can be resolved independently. If a resolution was wrong, run `vn undo` or restore the operation before the resolution, then resolve again. Sidecars are working-copy materialization only and are never snapshotted as tracked files. If a sidecar is missing, check out the conflicted commit again or re-run the merge or rebase that produced it.

Resolution memory is stored under `.veins/resolutions/`. An exact conflict reappearing later can be resolved automatically. Removing a recorded resolution from that directory prevents future reuse of that decision; it does not change history.

## Version and self-tests


`vn self-test` runs the format self-tests. `vn version` prints the program version and, inside a repository, the short hash of the working-copy commit. Both are useful when reporting a bug or checking a new build. A release build and a development build can open the same repository as long as the format marker is compatible.

## When to keep a copy


Before a risky operation on a repository that has no remote copy, copy the entire `.veins` directory or push the current bookmarks to a remote. Operation undo protects against most mistakes, but it cannot protect against filesystem corruption or deleting the store itself. `VN_FSYNC=1` reduces the chance of losing recent writes on a power failure at the cost of extra synchronization.

The next page, [Command reference](./commands.md), gathers every command and option in one place.
