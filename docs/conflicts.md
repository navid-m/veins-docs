---
title: Merging and conflicts
description: Merge revisions, inspect conflicts, resolve them, rebase changes, and reuse resolutions.
---


A merge combines the working-copy change with one or more revisions. The command requires a message and never fails because of a conflict. Values that cannot be combined are stored as conflict objects, and the resulting commit remains a normal commit that can be inspected, described, rebased, or built upon.

```sh
vn merge -m "merge feature" feature
vn merge -m "merge release and fixes" release hotfix
vn xs
```


Merging several revisions at once is supported. The working-copy commit is the first parent, and each named revision adds another parent. An empty, undescribed working copy is collapsed into its parent instead of creating an empty merge commit.

## The merge model


A three-way merge of sides `S1` and `S2` with common base `B` is represented as the sum `S1 + S2 - B`. The terms keep their signs. Equal additions and removals cancel. If only one addition survives, the merge resolves to that value. If several survive, the result is a conflict object whose additions are the surviving sides.

The first surviving addition is called ours and the second is called theirs. Ours always means the current working-copy side, not a bookmark name. A merge with more than three terms keeps the extra additions in order and names later sidecars `.theirs2`, `.theirs3`, and so on.

Conflicts live in history. A commit that contains a conflict entry is a normal commit, and later commits can be built on top of it. Resolving a conflict replaces the conflict value with an ordinary value in a descendant commit. The original conflict remains in history as evidence of the decision.

## Merge bases and tree merging


The common ancestor of two commits is their lowest common ancestor in the commit graph. If several common ancestors exist, their trees are folded with the same algebra to produce a virtual base without creating a virtual commit. That base is used for the final tree merge. This avoids the intermediate conflict markers and synthetic commits that a recursive merge would create.

Tree merging walks every name present on any side. Entries that resolve are used directly. If all remaining terms are subtrees, the merge recurses into them. If all remaining terms are files, the merge tries a file merge. Mixed kinds, such as a file against a directory or a deletion against a modification, become conflict values.

Rename detection runs before the per-name merge. Recorded renames are composed across the commits between the base and each side. When a side renamed a path and the other side modified the old path, the modification applies to the new path. If both sides renamed the same path to different destinations, the result is a conflict at the original path.

## File merges


Text files are merged line by line after the differing windows are located. Identical chunk ranges are copied directly, and a histogram diff is computed only for the changed regions. Two hunks conflict when their base ranges overlap; the default `merge.adjacent` setting also treats touching hunks with no unchanged line between them as conflicting. Setting `merge.adjacent` to `merge` relaxes that rule.

A file is treated as binary for merge purposes when `.vnmergedata` marks it as binary. Binary files do not merge at the content level; they resolve only through the conflict algebra, which usually means choosing one side during resolution. Declare binary formats explicitly rather than relying on content inspection.

More than two additions are folded left to right. If any fold step conflicts, the original simplified terms are kept as the conflict value rather than silently discarding a side.

## Conflict output


`vn xs` renders unresolved conflicts as a tree, grouped by directory, with the conflicting line ranges for each side:

```text
3 conflicts
├─ src/
│  ├─ main.rs  text
│  │  ├─ ours   2-2
│  │  ├─ theirs 2-2
│  │  └─ base   2-2
│  └─ sub/
│     └─ util.rs  delete/modify
└─ story.txt  text
   ├─ ours   1-1, 5-5
   ├─ theirs 1-1, 5-5
   └─ base   1-1, 5-5
```


Use `vn xs -porcelain` for tab-separated, machine-readable output. The columns are the path, the conflict kind, and comma-separated base, ours, and theirs line ranges. `vn resolve -list` is an alias for the same listing.

On a terminal the output is coloured: ours is green, theirs is cyan, base is dim, and each tree level uses its own branch colour. Set `NO_COLOR=1` to disable colour.

`vn ls` uses the same tree style, with branches colour-coded by depth:

```text
.
├─ docs/
│  └─ guide.txt
├─ src/
│  ├─ main.rs
│  └─ sub/
│     └─ util.rs
└─ story.txt
```


## Sidecars


The working copy materializes a conflicted path as a clean file plus three sidecars named after the path with `.base`, `.ours`, and `.theirs` suffixes. The clean file contains the ours side in contested regions and applies non-conflicting hunks from both sides, but it never contains conflict markers.

The sidecars are not snapshotted while the path is conflicted. Editing the clean file records a draft, not a change to the stored conflict. The draft survives undo and checkout, and resolving the path uses the current draft or a chosen side. A file-versus-directory conflict uses the ours side for the clean path and writes the other side as a sidecar file or directory.

If materializing a sidecar would overwrite a different tracked or untracked path, the command fails before modifying the working copy and reports the collision. Empty directories are not tracked, so a directory sidecar only exists when it contains a file.

## Resolving


Resolve a path by taking one side with `vn resolve -take ours|theirs|base`, by editing the file and running `vn resolve <path>`, or by running an external tool with `-tool`. The tool receives `$BASE`, `$OURS`, `$THEIRS`, and `$OUTPUT` substitutions. Passing only `-take` or `-tool` without a path selects every remaining conflict.

```sh
vn resolve -take theirs story.txt
vn resolve -tool 'cp $OURS $OUTPUT' story.txt
vn resolve src/
vn resolve -list
```


Resolution replaces the conflict value with an ordinary file value in a new working-copy commit and removes the sidecars for that path. The conflict object remains in history, so the decision is still inspectable. Resolving one path does not require resolving every conflict at once, and the working copy remains usable between resolutions.

Resolution propagates through descendants. If a conflict is resolved identically in a descendant, the algebra cancels it without another user decision. If a descendant introduced a different change on top of the conflict, that change remains a normal three-way decision.

## Rebasing


Rebasing rewrites a source change and its descendants onto a new destination. It takes `-s` for the source and `-d` for the destination. Each rewritten tree is computed as `tree(C) + tree(P') - tree(P)`, so the change introduced by `C` is applied to the new parent. Merge commits apply the same formula for each parent.

Conflicts are handled with the same conflict values and sidecars. A conflicted commit can be rebased further, and conflicts can cancel algebraically when a later change removes the difference. Rebasing records one operation even when many commits are rewritten.

## Resolution memory


Veins records exact conflict resolutions under `.veins/resolutions/`. The key is the hash of the simplified conflict object, and the value is the resolved blob. Whenever a merge or rebase produces an identical conflict, the stored resolution is applied automatically and the operation description reports how many resolutions were reused with a suffix such as `(rerere 2)`.

Only exact conflicts are reused. A conflict that differs in one term is a new conflict and requires a new decision. Resolution memory is local to the repository and is not pushed or fetched.

## Choosing a resolution strategy


Taking ours is appropriate when the current working-copy side is authoritative. Taking theirs is appropriate when the incoming side should win. Taking base restores the common ancestor version. Editing the clean file is appropriate when both sides contain useful changes. An external tool is useful for structured formats that need a syntax-aware merge.

For generated files, mark the path as binary in `.vnmergedata` if content merging is meaningless, or keep the generated files out of history with an ignore rule. No merge strategy can reliably combine two independent regenerations of the same large artifact.

The next page, [Remotes and collaboration](./remotes.md), covers sharing history over the native protocol.
