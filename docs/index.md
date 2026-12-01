---
title: Veins
description: A fast, self-contained version control system with structured conflict handling.
slug: /
---

[Veins](https://veins.pages.dev) is a cross-platform version control system for source code that aims to outperform Git for workflows with massive diffs and frequent pushes. It also aims to adopt a more seamless and ergonomic merge model. The name of the CLI is `vn` on all platforms.

The Veins VCS is designed for projects where history contains large diffs, generated files, frequent pushes, and long-lived parallel work. Instead of an index and a stash, the working copy is itself a commit that is snapshotted whenever a state-changing command runs. Every state-changing command also records an operation, so merges, rebases, checkouts, and conflict resolutions can be undone without rewriting the repository.

A merge never fails in Veins. When two changes cannot be combined, the merged tree contains a conflict value. The working copy writes the clean file together with `.base`, `.ours`, and `.theirs` sidecars, and the conflict remains part of history until it is resolved. The file you edit never contains `<<<<<<<` markers.

Veins also speaks Git. Existing Git history can be imported, Veins history can be exported back to Git, and Git remotes can be used for collaboration. The bridge keeps a Git mirror inside the repository, but Veins itself does not link against a Git library and does not need a Git installation to store or merge its own history.

## Start here

| Guide                            | What it covers                                                                                         |
| -------------------------------- | ------------------------------------------------------------------------------------------------------ |
| [Install](./install.md)          | Building and installing `vn`, first configuration, environment variables, and verification.            |
| [Quick start](./quickstart.md)   | Creating a repository, recording changes, inspecting history, branching, merging, and recovering work. |
| [How Veins works](./concepts.md) | The commit, working-copy, operation, conflict, and content-addressing model.                           |

## Common Functionality

| Guide                                     | What it covers                                                                                                 |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| [Managing changes](./changes.md)          | Describing and starting changes, amending messages, reverting, restoring paths, and undoing operations.        |
| [History and revisions](./history.md)     | Reading the log, showing commits, comparing revisions, listing trees, and resolving revision names.            |
| [Bookmarks and tags](./bookmarks.md)      | Movable bookmarks, fixed tags, current and detached working copies, and remote-tracking refs.                  |
| [Files and ignores](./files.md)           | Tracked paths, removal, renames, ignore rules, attributes, line endings, clean-up, and restoring files.        |
| [Merging and conflicts](./conflicts.md)   | The merge model, conflict output, sidecars, resolution strategies, rebase, and resolution memory.              |
| [Remotes and collaboration](./remotes.md) | Native remotes, cloning, fetching, pulling, pushing, TLS pins, keys, access control, and serving repositories. |
| [Git interoperability](./git.md)          | Import, export, lazy materialization, Git fetch and push, mirroring, and leaving Veins.                        |

## Reference

| Guide                                  | What it covers                                                                                    |
| -------------------------------------- | ------------------------------------------------------------------------------------------------- |
| [Command reference](./commands.md)     | Every command, alias, option, and exit behaviour in one place.                                    |
| [Configuration](./configuration.md)    | Local and global settings, identity, editor, pager, history limits, merge behaviour, and remotes. |
| [Repository internals](./internals.md) | The `.veins` layout, object model, packs, operation log, working-copy files, and Git mirror.      |
| [Performance](./performance.md)        | Benchmark results, measurement environment, and how to interpret them.                            |
| [Repair and recovery](./recovery.md)   | Undo, operation restore, file restore, integrity checks, repacking, and interrupted work.         |

Use the search field at the top of the sidebar to search every page. Search matches titles, headings, command names, and body text.
