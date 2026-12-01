---
title: Managing changes
description: Describe, start, amend, revert, restore, and undo changes in the working copy.
---


Veins keeps one implicit working-copy commit. Files on disk are snapshotted into it whenever a state-changing command runs, so the working copy is always a real commit that can be inspected, diffed, moved, and restored. There is no staging area and no stash.

## Starting and describing changes


A new repository begins with an empty working-copy change. After you write files, describe that change with `vn desc -message` or the shorter `-m` form. If the change is empty and undescribed, Veins may reuse it. If it already contains changes and you ask for another change, the current change must be described first.

Start the next change with `vn new`. The new change begins on top of the current working copy. You can also edit first and then use `vn go -message` to describe the current content and open a fresh change in one step.

```sh
vn desc -m "explain the change"
vn new
vn go -m "record this and continue"
```


`vn describe` and `vn commit` are aliases for the describe-and-open workflow when used with `-m`. A commit with no changes is not created. Veins does not add empty commits implicitly, and `vn go` reports that there is nothing to commit when the working copy matches its parent.

`vn status` compares the working copy with its parent. `vn diff` prints the patch, `vn show` inspects a recorded commit, and `vn log` browses the graph. A path that is present on disk but not tracked becomes part of the next snapshot unless it is ignored.

## Amending messages


`vn amend <rev> -m <message>` rewrites a commit’s message and updates all descendants. The change identifier is preserved, so the logical change keeps its identity even though the commit hash changes. A commit reachable from a remote ref is protected from amendment; fetch and merge the remote change first, or work on a copy that has not been pushed.

Amending is useful for correcting a typo or expanding a description. It is not a method for changing file content. Uncommitted file content is handled by editing the working copy and letting the next snapshot record it.

## Reverting a revision


`vn revert <rev>` replaces the working-copy tree with the tree of the revision. Only paths that are already tracked are refreshed, and untracked files are never added. The working-copy commit keeps its parent, and the result is left as the current change, so a later `vn go -m` records it.

Revert is the right tool when the entire tree should become an older state. It is intentionally broad. For a single file, use `vn rst` instead.

## Restoring selected paths


`vn rst <path>...` restores matching files, directories, or globs from the working copy’s parent. `-r` or `-rev` selects another revision. Only matching paths are written, so unrelated working-copy edits are preserved.

```sh
vn rst docs/
vn rst docs/MERGE_CONFLICTS.adoc
vn rst hello.txt -r v1.0
```


The default revision is the parent of the working-copy commit, which is the last recorded state. Restoring an older revision leaves the file modified relative to the parent, which is expected. The command snapshots the result so status immediately reflects the restored content. A selector that matches nothing in the chosen revision is an error, and a selector outside the repository is rejected.

## Undoing operations


Every state-changing command records an operation. `vn undo` records a new operation that restores the previous operation view. The operation log can be inspected with `vn op log`, and older states can be restored with `vn op restore <op>` or `vn op revert <op>`.

`vn op restore` makes the current view equal to the view of the selected operation. `vn op revert` applies the inverse effect of that operation using the same three-way algebra used for merging. Both create new operations and leave the log append-only. Undo is itself undoable.

This mechanism is broader than commit history. A bad merge, an accidental rebase, a checkout, or a conflict resolution can all be undone because the operation log stores the view separately from the commits.

## Detached working copies


Checking out a bookmark makes that bookmark current. Checking out a hash or tag leaves the working copy detached, with no current bookmark. A detached working copy can still be described, amended, or used as the base of a new bookmark. Moving back to a bookmark with `vn co <name>` makes that bookmark current again.

The next page, [History and revisions](./history.md), covers revision names and inspection commands.
