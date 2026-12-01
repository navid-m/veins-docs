---
title: Files and ignores
description: List, remove, move, ignore, attribute, clean, and restore tracked and untracked files.
---


The working copy is the source of truth for tracked files. A command takes a snapshot before it acts, so a file on disk becomes part of the next change unless it is excluded by an ignore rule. `vn ls` shows the tracked tree, and `vn ls -plain` prints one path per line.

## Removing and moving


`vn rm` removes tracked paths from the working-copy tree. Files stay on disk by default; `-delete` removes them from disk as well. Arguments may be literal paths or globs and are resolved relative to the current directory. Supported wildcards are `*`, `?`, and `**`; `*` and `?` do not cross directory separators.

```sh
vn rm old.c
vn rm -delete build/
vn rm 'src/*.tmp'
```


Because the next snapshot would add an ignored-by-nothing file back into the tree, `vn rm` warns when a removed path remains on disk. Add an exclude rule or use `-delete` if the path should stay untracked.

`vn mv <from> <to>` moves a tracked file. The following snapshot records the rename. Exact renames are detected automatically when a deleted path and an added path have the same content ID. Similarity detection also records renames when `rename.autodetect` is `similar`, which is the default; setting it to `off` records only explicit `vn mv` moves.

## Ignore rules


Ignore rules live in the repository-root `.vnexclude` file and use Git ignore syntax. Add patterns with `vn ex`. The command accepts files, directories, and globs, and resolves them relative to the current directory.

```sh
vn ex '*.log'
vn ex build/
vn ex 'docs/generated/**'
```


When the shell expands a simple pattern such as `*.log` into the files that match it, Veins reconstructs the common glob and writes `*.log` instead of every expanded filename. A single explicit path stays literal when other files with the same extension exist, and a path such as `./hello.log` always stays literal. This makes `vn ex *.log` convenient without surprising an explicit literal file selection.

`.gitignore` files are also honoured, so a repository that came from Git keeps its existing ignore behaviour. `.vnexclude` is not the same file as `.gitignore`; adding an exclude writes to `.vnexclude` only.

## Cleaning untracked files


`vn clean` deletes untracked files that match ignore rules. It prompts when standard input is a terminal and requires `-f` otherwise, which protects scripts from deleting files by accident. Only ignored files are candidates; tracked files are never removed by `clean`.

```sh
vn clean
vn clean -f
```


## Attributes and line endings


Attributes are stored in `.vnattribs` and control generated-file accounting, text or binary classification, and line endings. Commands such as `vn attr gen`, `vn attr bin`, and `vn attr lf` add or replace a rule for a glob, while `vn attr rm` removes one and `vn attr ls` lists the parsed rules.

```sh
vn attr gen '*.ssa' '*.bin'
vn attr bin '*.exe'
vn attr lf '*.c'
vn attr crlf '*.cmd'
vn attr rm lf '*.c'
```


A file marked generated is excluded from language and line-count totals unless `vn inf -inc-gen` is used. A file marked binary is classified as binary for repository tooling and display. An `eol` attribute normalizes text to LF in the store and writes the requested line ending on checkout. Later matching rules override earlier ones.

`.vnmergedata` assigns merge behaviour to paths. `merge=text` is the default for non-binary files, and `merge=binary` refuses content merging so the conflict is resolved only through tree values. The merge policy is read from the tracked tree at merge time.

Merge commands read `.vnmergedata` from the tracked tree. Regeneration commands are not loaded from repository files, so checking out a repository cannot cause arbitrary code to run.

## Restoring files


`vn rst <path>...` restores matching paths from the working copy’s parent, or from a revision named with `-r`. It works on files, directories, and globs, and only writes matching paths. This is the safe way to recover a deleted file without reverting other working-copy changes.

```sh
vn rst docs/
vn rst docs/quickstart.adoc
vn rst src/ -r v1.0
```


The next page, [Merging and conflicts](./conflicts.md), explains how changes combine when histories diverge.
