---
title: Command reference
description: Every Veins command, its options, and its aliases.
---


This page is the quick reference for the `vn` command. The workflow pages explain how the commands fit together; this page describes what each command accepts and what it changes.

## Repository basics


`vn init [path]` creates a repository at the given directory, defaulting to the current directory. `-git-import:<gitdir>` imports an existing Git repository, `-remote:<url>` configures a native remote after import, and `-remote-name:<name>` chooses the remote name, which defaults to `o`. Re-running init on an existing repository verifies the format marker.

`vn version` prints the program version and, inside a repository, the short working-copy hash. `vn about` prints project attribution and links. `vn help [command]` prints usage for the program or one command. `vn self-test` runs the format self-tests.

`vn inf [-inc-gen]` shows repository statistics, including file counts, language shares, line counts, and author shares. Generated paths are excluded unless `-inc-gen` is passed. `vn fsck [-verbose] [path]` verifies the store and operation log. `vn repack [-level:<1-19>] [-verbose] [path]` and its alias `vn gc` rewrite packs conservatively.

## Working copy


`vn status` shows working-copy changes relative to the parent commit. `-t` prints a table with status, kind, and path columns. `-p` or `-porcelain` prints stable lines, with renames shown as `R <old> -> <new>`. The aliases are `vn stat` and `vn s`.

`vn new [<rev>...]` starts a new empty change on top of the working copy or the named revisions. An undescribed working-copy change with content must be described first. An empty undescribed working copy is replaced rather than entering history.

`vn desc [-m <message>] [<message>]` sets the working-copy commit message. `vn describe` is an alias. With no message it opens the editor. `vn go -m <message>` sets the message and starts a new change; `vn commit` is an alias for this workflow. A non-empty message is required and a change with no content is not committed.

`vn amend <rev> -m <message>` rewrites a commit message and updates descendants. Commits reachable from a remote ref cannot be amended. The change identifier is preserved.

`vn co [rev]` checks out a revision into the working directory. Checking out a bookmark makes it current; checking out a hash or tag detaches the working copy. `vn checkout` is an alias.

`vn revert <rev>` replaces the working-copy tree with the tree of the revision without creating a commit. Only tracked paths are refreshed and untracked files are never added. The result remains the current working-copy change.

`vn rst [-r|-rev <rev>] <path>...` restores matching files, directories, or globs from the working-copy parent, or from the named revision. Only matching paths are written and the command snapshots the result. `vn restore` is an alias.

`vn undo` records an operation that restores the previous operation view. `vn op log` lists operations. `vn op restore <op>` restores the view of an operation, and `vn op revert <op>` applies its inverse effect. Operation IDs accept unique prefixes.

## History and inspection


`vn log` shows history newest first. `-a` or `-all` shows the full graph, `-rev <rev>` restricts the set, `-lN` or `-l N` limits to the newest N, `-fN` or `-f N` takes the oldest N in oldest-first order, `-no-col-titles` omits the header, and `-p` pages the result. The alias `vn l` is accepted, and the bare `lN` and `fN` argument forms are also accepted.

`vn show [rev] [-a] [-no-col-titles]` prints metadata, message, and the diff against the first parent. It pages by default on a terminal. `vn diff [-a] [-rev <rev>] [<rev> <rev>] [<path>]` compares the working copy with its parent, compares two revisions, or filters a diff by path. `vn d` is an alias.

`vn hash [rev] [-rev <rev>] [-short|-long]` resolves a revision to a full or shortened commit hash. `vn ls [rev] [-rev <rev>] [-plain|-p]` prints the tracked tree, or one path per line with `-plain`.

A revision is `@`, a bookmark, a tag, a remote-tracking ref, a change identifier, or a commit hash. Unique prefixes are accepted. Change identifiers survive amendments and rebases; commit hashes do not.

## Bookmarks and tags


`vn bmk set <name> [-rev <rev>]` creates or moves a bookmark, defaulting to `@`. `vn bmk mv` is an alias. `vn bmk rename [<old>] <new>` renames a bookmark, defaulting to the current one. `vn bmk ls [-no-col-titles]` lists bookmarks and marks the current one with a star. `vn bmk rm <name> [-push]` deletes a bookmark and optionally deletes it from the active remote. `vn b` is an alias for `vn bmk`.

`vn tag set <name> [-rev <rev>]` creates or moves a tag. `vn tag ls [-no-col-titles]` lists tags. `vn tag rm <name> [-push]` deletes a tag and optionally deletes it from the remote. `vn tag latest` prints the newest tag by target committer time, breaking ties by natural name order.

## Files and ignores


`vn rm [-delete] <path>...` removes tracked paths from the working-copy tree. Files stay on disk unless `-delete` is used. Arguments may be literal paths or globs using `*`, `?`, and `**`.

`vn mv <from> <to>` moves a tracked file. The following snapshot records the rename. Exact content matches are recorded automatically; similarity detection follows the `rename.autodetect` setting.

`vn ex <pattern>...` appends Git ignore patterns to `.vnexclude`. Arguments are relative to the current directory. A simple shell-expanded glob is reconstructed and stored as the glob, while an explicit path stays literal.

`vn clean [-f]` deletes untracked files matched by ignore rules. It requires `-f` when standard input is not a terminal.

`vn attr gen|txt|bin|lf|crlf|cr <glob>...` adds or replaces `.vnattribs` rules. `vn attr rm <attr> <glob>...` removes a rule, and `vn attr ls` lists parsed rules. `vn edit [<path>...]` opens paths in the configured editor, defaulting to the current directory.

## Merging and conflicts


`vn merge -m <message> <rev>...` creates a merge commit from the working-copy commit and one or more revisions. The merge never fails because of content conflicts. An empty undescribed working copy is collapsed into its parent. A non-empty message is required.

`vn rebase -s <source> -d <destination>` rewrites the source change and its descendants onto the destination. `-source` and `-destination` are the long forms.

`vn xs [-porcelain]` lists conflicted paths. The default output is a tree with conflict kind and line ranges. `-porcelain` prints tab-separated path, kind, base ranges, ours ranges, and theirs ranges. `vn resolve -list` is an alias.

`vn resolve [-take ours|theirs|base] [-tool <command>] [<path>...]` resolves conflicts. A path may be a file, directory, or glob. With `-take` or `-tool` and no path, all conflicted paths are selected. Without `-take`, the current file content is recorded. `-tool` substitutes `$BASE`, `$OURS`, `$THEIRS`, and `$OUTPUT`.

## Configuration


`vn cfg` lists the current scope. `vn cfg <key>` prints a value, `vn cfg <key> <value>` sets one, and `vn cfg -unset <key>` removes one. `-global` uses the user configuration file. `vn cfg -d` prints defaults and `-d -i` includes internal keys. The `get`, `set`, `list`, and `unset` subcommand words are accepted as well.

## Remotes and native protocol


`vn remote add <name> <url> [-key:<name>] [-pin:<hash>]`, `vn remote set-url`, `vn remote list`, and `vn remote remove` manage native remotes. The active remote is selected from `remote.current`, `remote.default`, `o`, and the first configured remote.

`vn clone <url> [-blobs:<head|none|all>] [-key:<name>] [-pin:<sha256>] [-autopin] [path]` clones over `file://`, `ssh://`, or `veins://`. It records the source as remote `o` and sets the default remote.

`vn fetch [-key:<name>] [-pin:<sha256>] [-autopin] [<remote>] [path]` downloads new history and chunks. `vn pull [-merge] [<remote>] [path]` fetches and fast-forwards the current bookmark, or merges a divergence with `-merge`. `vn pl` is an alias. `vn push [<remote>] [<bookmark>] [path]` pushes a bookmark and its reachable tags. `vn psh` is an alias. `vn gg [<remote>|<url>]` fetches the active remote or clones a URL.

`vn serve -stdio <repo> [-quota <bytes>]` serves one repository over standard input. `vn serve -listen <addr:port> -root <dir> -tls-cert <file> -tls-key <file> [-quota <bytes>]` serves repositories over TLS.

`vn key generate|list|show|import` manages Ed25519 keys. `vn auth use|list|remove` records which key is used for a host or URL. `vn access add|list|remove|anonymous` manages a served repository’s access file. `vn whoami [<remote>|<url>]` reports the role and key fingerprint granted by a server.

## Git bridge


`vn git import [-source:<gitdir>] [-remote:<url>] [-remote-name:<name>] [path]` imports Git reachable history. `vn git export [path]` exports commits reachable from bookmarks and tags into `.veins/git`. `vn git materialize [path]` replaces lazy Git-backed blobs with canonical Veins blobs.

`vn git fetch [<remote>] [path]` fetches into the mirror and imports. `vn git push [<remote>] <bookmark> [path]` exports and pushes a bookmark. `vn git mirror list|push|pt` manages Git mirror refs, with `-dry-run`, `-prune`, `-strict`, and `-no-force`. `vn git remote add|list|remove` manages Git remotes used by the mirror.

## Exit and diagnostics


A successful command exits with status zero. A usage error, an unknown revision, a missing path, a failed integrity check, or an unavailable promisor exits non-zero and prints an error. Warnings do not change the exit status unless the command could not complete its requested change. Colour is disabled by `NO_COLOR` or a non-terminal standard output unless `FORCE_COLOR` is set.
