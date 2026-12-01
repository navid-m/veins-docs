---
title: Quick start
description: Create a repository, record changes, inspect history, branch, and merge.
---


A Veins repository is a normal directory with a `.veins` store. The working copy has no staging area. Every command that changes state snapshots the files on disk first, so the edit you just made is already part of the next change.

## Create the repository


Create a directory and initialize it. Write a file, describe the initial change, and give the current line of work a bookmark. A new repository starts with an empty working-copy change, so no separate `new` command is needed before the first description.

```sh
vn init demo
cd demo
printf 'hello\n' > hello.txt
vn desc -m "initial import"
vn bmk set main
```


`vn desc` sets the message on the current working-copy commit. `vn bmk set main` points the bookmark `main` at that commit and makes it current. The commit is now part of history, and the working copy continues on top of it.

## Record another change


Edit the file, check what changed, and record the change. `vn go` describes the current working copy and opens a fresh change in one step.

```sh
printf 'hello again\n' > hello.txt
vn status
vn go -m "greet again"
vn log
```


`vn status` compares the working copy with its parent. `vn go -m` writes a commit for the current content and starts a new empty change on top. `vn log` shows both commits, with `@` marking the working-copy commit. There is no `git add` step because the snapshot already contains the edit.

## Inspect history


`vn log` shows the newest changes first. `vn show` prints one commit with its diff, and `vn diff` compares the working copy with its parent. `vn ls` prints the tracked tree, while `vn ls -plain` prints one path per line.

```sh
vn log -a
vn show
vn diff
vn ls
```


A revision can be `@`, a bookmark, a tag, a change identifier, or a commit hash. `vn hash` resolves one to a full hash, and `vn hash -short` prints twelve characters. `vn show` and `vn diff` page automatically when output is a terminal.

## Branch and merge


Bookmarks are movable names. Create a feature bookmark from the current commit, record work there, then return to `main` and merge. The merge always creates a commit and never stops with an error because of conflicts.

```sh
vn bmk set feature
printf 'feature work\n' > feature.txt
vn go -m "add feature"
vn co main
vn merge -m "merge feature" feature
```


If both sides changed the same lines, the merge stores conflict values. Run `vn xs` to see the conflicted paths and their line ranges. The working copy contains the clean file plus `.base`, `.ours`, and `.theirs` sidecars. Resolve with `vn resolve -take theirs <path>`, by editing the file and running `vn resolve <path>`, or with `vn resolve -tool '<command>' <path>`.

## Undo and restore


Every state-changing command records an operation. `vn undo` restores the previous operation view, and `vn op log` lists the operation chain. `vn revert <rev>` replaces the working tree with a revision without creating a commit. `vn rst <path>` restores only selected paths, which is the safe way to recover a deleted file without disturbing other edits.

```sh
vn op log
vn undo
vn rst docs/
vn rst hello.txt -r main
```


| Next | What it covers |
| --- | --- |
| [Managing changes](./changes.md) | The full change model, amending, reverting, restoring paths, and undo. |
| [Merging and conflicts](./conflicts.md) | Resolution strategies, sidecars, rebase behaviour, and resolution memory. |
| [Command reference](./commands.md) | Every command and option when you need a quick lookup. |
