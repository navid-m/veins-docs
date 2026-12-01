---
title: Bookmarks and tags
description: Use movable bookmarks, fixed tags, checkout, and remote-tracking refs.
---


Bookmarks are movable names for commits and behave like branches. The current bookmark advances when you record a new change. Create or move one with `vn bmk set`, rename it with `vn bmk rename`, list it with `vn bmk ls`, and remove it with `vn bmk rm`. The listing marks the current bookmark with a star.

```sh
vn bmk set main
vn bmk set feature -rev @
vn bmk rename feature experiment
vn bmk ls
vn bmk rm experiment
```


`vn bmk mv` is an alias for `vn bmk set`, so it moves a bookmark to a revision. Passing `-push` to `bmk rm` also deletes the bookmark from the active native remote. The remote delete is compare-and-delete; if the remote bookmark has moved, the deletion is rejected.

## Current and detached working copies


Checking out a bookmark with `vn co` makes it current. Checking out a hash or tag leaves the working copy detached. A detached working copy can still be described, amended, or used as the base of a new bookmark. The current bookmark name is stored in local configuration and controls which bookmark advances when a new change is recorded.

`vn co main` is the usual way to return to a bookmark. `vn co <hash>` is useful for inspecting old work, but remember that new changes made in a detached working copy do not advance any bookmark until you set one explicitly.

## Remote-tracking refs


Fetching updates remote-tracking refs, not local bookmarks. A remote bookmark is available under names such as `origin/main`, and a local bookmark can be moved to it with `vn bmk set main origin/main` or through a merge and pull. This separation makes a fetch safe: it never changes the work you are editing.

The active remote is selected from `remote.current`, then `remote.default`, then `o`, then the first configured remote. `vn push` uses the current bookmark when no bookmark is named. `vn push` also sends tags reachable from the pushed bookmark.

## Tags


Tags are fixed names for releases and other important commits. Manage them with `vn tag set`, `vn tag ls`, and `vn tag rm`. The `vn tag latest` command prints the newest tag by the committer timestamp of its target commit, with natural name order used to break ties.

```sh
vn tag set v1.0
vn tag set v1.1 -rev main
vn tag ls
vn tag latest
vn tag rm v1.0
```


Tags are exported as Git tags by the Git bridge and imported from Git tags. Unlike bookmarks, they do not carry remote-tracking state. `vn tag rm -push` also deletes the tag from the active native remote.

## Choosing a pointer


Use a bookmark for work that moves, such as a mainline, a feature branch, or a release branch. Use a tag for a point that should stay fixed, such as a released version. Use a commit hash or change identifier for temporary inspection. The working-copy name `@` is always available and always refers to the current commit.

The next page, [Files and ignores](./files.md), covers tracked paths, excludes, and attributes.
