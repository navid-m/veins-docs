---
title: How Veins works
description: The commit, working-copy, bookmark, operation, conflict, and storage model.
---


Veins is built around a small number of concepts that explain most of its behaviour. Understanding them makes commands such as `vn undo`, `vn amend`, `vn rebase`, and `vn resolve` predictable instead of magical.

## History is a graph of snapshots


A commit records a complete tree, its parents, an author and committer, a message, a change identifier, and optional rename information. Trees and file contents are content addressed. Objects are named by a BLAKE3 hash of their type and canonical body, so identical content is stored once and a commit’s identity follows from its content and metadata.

Large files are split into content-defined chunks. File manifests describe the chunks in a tree-shaped structure, so unchanged regions of a revised file reuse the same chunk IDs. This is why Veins can store many revisions of a large file without rewriting the entire file for every change.

A commit’s tree contains file entries, executable entries, symbolic links, subtrees, Git submodules, and conflict entries. A commit is considered conflicted when its tree contains a conflict entry anywhere below the root. Conflict status is derived from the tree rather than stored as a separate flag.

## The working copy is a commit


The working copy is represented by a commit, conventionally written as `@`, recorded in the repository view. Before a state-changing command runs, Veins snapshots the files on disk into that commit. Read-only commands compute the working-copy tree in memory and do not write objects or operations.

There is no index and no stash. An edit becomes part of the next recorded change automatically. `vn status` compares the working-copy tree with the parent tree, which is why it can show added, modified, deleted, renamed, and conflicted paths without a staging step.

A new repository starts with an empty working-copy change. `vn desc` names it, `vn new` opens another empty change on top of it, and `vn go` describes the current content and opens the next change in one command. A working-copy commit with changes must be described before it can enter history with another change on top.

## Changes, hashes, and divergence


A commit hash identifies a complete object, including its parents and message. A change identifier identifies the work itself. The identifier is created when a change is first made and is copied when the commit is amended, rebased, or squashed. That is how Veins can tell that a rewritten commit is the same logical change even though its hash changed.

A change identifier is short and readable, such as `k4m2`. If two visible commits share a change identifier, the change is divergent. `vn log` flags divergence, and the two commits are addressed by hash until one is rewritten or abandoned.

Revisions accept the working-copy name `@`, bookmark and tag names, change-identifier prefixes, and commit-hash prefixes. A unique prefix is enough. Ambiguous or unknown revisions produce an error rather than selecting one arbitrarily.

## Bookmarks and tags


Bookmarks are movable pointers to commits and behave like branches. The current bookmark advances when a new change is recorded. Checking out a bookmark makes it current, while checking out a hash or tag leaves the working copy detached. A bookmark may be conflicted if concurrent operation merges produce more than one target, in which case it resolves like any other conflict.

Tags are named pointers meant for releases. They are stored in the same view as bookmarks, but they are exported as Git tags and do not carry remote-tracking state. `vn tag latest` chooses the tag whose target has the newest committer timestamp, breaking ties by natural name order.

Remote-tracking refs are separate from local bookmarks. Fetching updates remote refs without moving the current bookmark. Merging, pulling, or explicitly setting a bookmark is what moves local work.

## Operations are the safety net


Every state-changing command creates an operation that records the resulting view. An operation has parents, a view, timestamps, host and user information, a description, and optional tags. The operation log is a directed acyclic graph stored under `.veins/op-heads/`.

Because the operation log is separate from commit history, undo does not rewrite commits. `vn undo` records a new operation whose view restores the previous state. `vn op restore` restores the view of a specific operation, and `vn op revert` applies the inverse effect of an operation. Undo is itself undoable, and old objects remain available until garbage collection expires the operations that reference them.

Concurrent processes can create two operation heads. The next command merges the views with the same three-way algebra used for file conflicts. No global lock is required for correctness, and a conflicted bookmark is a normal result that can be resolved later.

## Conflicts are values


A three-way merge of sides `S1` and `S2` with common base `B` is represented as the sum `S1 + S2 - B`. The terms are kept in a conflict object rather than written into a file. Equal additions and removals cancel. If only one addition survives, the value resolves automatically. If several survive, the result is a conflict.

Conflict objects can contain files, subtrees, executable bits, symlinks, or absent values. A file-versus-directory change, a delete-versus-modify change, and two different edits to the same line all use the same model. Commits remain usable while conflicts are present, and a descendant can be rebased on top of a conflicted commit without losing the unresolved value.

The working copy materializes a conflicted file as the clean merged file plus `.base`, `.ours`, and `.theirs` sidecars. The clean file uses the ours side in contested regions and applies non-conflicting hunks from both sides. No conflict markers are inserted. Resolution replaces the conflict value with an ordinary file value in a new commit, and stored resolutions can be reused when the exact same conflict appears again.

## Storage, packs, and the Git bridge


The object store has no loose-file format. New objects are written into immutable pack files with matching indexes. Packs contain compressed records, and large chunks may be stored as zstd deltas against an earlier chunk. Every read verifies the object hash. Repacking rewrites packs without changing object identity, and garbage collection retains objects reachable from live operations.

The Git bridge is a bare Git repository under `.veins/git`. Import converts Git commits, trees, and blobs into Veins objects and records the ID mapping. Export writes Veins commits and refs back into the mirror. Git transport operations use the mirror as a staging area, which keeps Veins independent of Git’s transport protocols.

Continue with [Managing changes](./changes.md) for the command workflow.
