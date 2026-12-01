---
title: History and revisions
description: Read the log, show commits, compare revisions, list trees, and resolve revision names.
---


Veins history is a directed graph of commits. Every commit is a complete snapshot, and every change keeps a change identifier across amendments and rebases. The inspection commands are read-only in the sense that they do not create commits, although most state-changing commands snapshot the working copy before running.

## Reading the log


The default log shows the newest commits on the current line of history. `-a` or `-all` walks the full graph, `-rev` restricts the output to one revision, `-l` limits the result to the newest commits, and `-f` takes the oldest commits instead. Long output can be paged with `-p` when standard output is a terminal.

```sh
vn log
vn log -a
vn log -l 5
vn log -f 10
vn log -rev feature
```


The log prints aligned columns with the current working copy marked by `@`. Bookmarks that point at a commit follow the message in brackets. Divergent changes share a change identifier and are flagged. A conflicted commit is marked as such, so a merge that produced conflict values is visible in history.

Without `-a`, `-l`, `-f`, or `-p`, the log shows the number of commits configured by `log.default_amount`, which defaults to twenty. `-lN` and `-l N` are equivalent, as are `-fN` and `-f N`. The bare forms `lN` and `fN` are accepted for convenience.

Coloured output is used on a terminal. `NO_COLOR` disables it, and `FORCE_COLOR` enables it when output is redirected.

## Showing a commit


`vn show` prints a commit’s metadata, message, and diff against its first parent. It accepts the same revision forms as the other commands and defaults to `@`. `-all` prints the entire result without paging, and `-no-col-titles` omits the metadata labels.

```sh
vn show
vn show feature
vn show -no-col-titles
```


The metadata includes the commit hash, change identifier, author, date, parents, and bookmarks. The diff follows the message. When the commit has no parents, the diff is against the empty tree.

## Comparing revisions


`vn diff` without arguments compares the working copy with its parent. Passing two revisions compares them directly. `-rev <rev>` compares one revision with its parent. `-a` disables paging.

```sh
vn diff
vn diff main feature
vn diff -rev main
vn diff -a
```


The output is a unified diff with context. Removed lines are coloured red and added lines green on a terminal. Binary files are reported as binary changes rather than dumped into the terminal.

`vn hash` resolves a revision to its full 64-character hash. `-short` prints the twelve-character form. A hash prefix can be used anywhere a revision is accepted as long as it is unique.

## Listing trees


`vn ls` prints the tracked tree at a revision. The default output is a tree with directory branches colour-coded by depth. `-plain` prints one path per line, which is convenient for scripts, and `-rev` selects the revision explicitly.

```sh
vn ls
vn ls -plain
vn ls -rev feature
```


A tree contains regular files, executable files, symlinks, subtrees, Git submodules, and conflict entries. Empty directories are not tracked. A conflict entry appears at the path where the merge could not resolve a value.

## Revision syntax


A revision can be the working-copy name `@`, a bookmark, a tag, a remote-tracking ref such as `origin/main`, a change identifier, or a commit hash. Change identifiers and hashes accept unique prefixes. A revision that does not resolve uniquely is an error.

The current bookmark is stored in configuration as `bookmark.current`. It advances when a new change is recorded and is used by `vn push` when no bookmark is named. Moving the working copy to a hash or tag detaches it, and moving back to a bookmark reattaches it.

The next page, [Bookmarks and tags](./bookmarks.md), explains the names that point into this history.
