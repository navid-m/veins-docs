---
title: Git interoperability
description: Import and export Git history, materialize lazy blobs, and mirror refs.
---


Veins keeps a bare Git repository inside `.veins/git`. The Git bridge converts between Veins trees and commits and the Git object model, which lets an existing project move to Veins gradually and lets a Veins project publish to Git hosting. The bridge is a staged interface: Git transport commands operate on the mirror, and import and export translate objects between the mirror and the Veins store.

## Importing


`vn git import` reads commits and refs reachable from a Git repository and converts them into Veins objects. A new repository can be initialized and imported in one step, or an existing Veins repository can import from a source Git root. The working tree is checked out to the imported head when it is empty.

```sh
vn init project -git-import:/path/to/git-checkout
vn git import -source:/path/to/git-checkout
vn git import -source:/path/to/git-checkout -remote:veins://example.com/alice/project
```


Import maps Git blob, tree, and commit objects into the Veins object model and records the ID mappings in `.veins/git-map/`. Parents are converted before children. Git modes become file, executable, symlink, subtree, or submodule entries. Author, committer, message, parents, and extra headers are preserved. If a commit or tree cannot be reconstructed byte-for-byte in canonical form, the original Git bytes are stored in the raw mapping and are used verbatim on export.

Importing is idempotent. A commit whose Git SHA-1 is already in the mapping is not converted again. A native remote can be configured after a successful import with `-remote:` and `-remote-name:`; the default remote name is `o`. A Git host URL is not a Veins URL, so the mirror’s Git remotes are not copied into native remotes automatically.

## Lazy imports and materialization


An import does not have to read every blob. The bridge can store lazy blob identifiers that point into the Git mirror, keeping import time independent of total file size. Reading a lazy blob reads the corresponding Git object from the mirror, so checkout still produces the same bytes as Git.

`vn git materialize` replaces lazy Git-backed blobs with canonical Veins chunks. It rewrites the affected trees, commits, and refs, records one operation, and updates the mapping tables. Objects with no lazy descendants keep their IDs. If no lazy references remain, the command reports `already materialized` and creates no operation. Deleting `.veins/git` while lazy references remain makes those blobs unavailable.

```sh
vn git materialize
```


Repositories created by a native Veins clone use canonical chunks and do not depend on a Git mirror.

## Exporting


`vn git export` writes commits reachable from bookmarks and tags into the mirror. Commits are exported parents first. Raw objects are emitted unchanged when their tree and parents map to the same Git SHAs; otherwise the commit is serialized in Git’s canonical form. Blobs are SHA-1-hashed once per distinct Veins blob and cached in the mapping. Trees are written with Git’s entry sort order.

A native Veins commit carries an extra header containing its change identifier, so a later import can recover the change ID. Imported Git commits do not receive that header. Renames and change IDs are not otherwise representable in Git and are dropped. Timestamps are exported at one-second precision.

Conflicted commits are not exported. If a bookmark points through a conflicted commit, export advances the Git branch to the nearest exportable ancestor on the first-parent chain, or leaves the branch unchanged if none exists. `vn git export` reports such bookmarks. The working-copy commit is exported only when a bookmark points to it.

## Fetching and pushing


`vn git fetch` runs a Git fetch into the mirror and then imports the new commits into the Veins store. `vn git push` exports a bookmark and runs a Git push from the mirror. The default Git remote is `git.mirror`, then `origin`, then the only configured Git remote.

```sh
vn git fetch origin
vn git push origin main
```


Bookmarks map to Git branches under `refs/heads/`, and tags map to `refs/tags/`. Remote-tracking state from Git is imported under the mirror’s remote refs, but native Veins bookmarks move only through explicit commands.

## Mirroring


`vn git mirror push` exports every bookmark and tag and force-pushes them to the selected Git remote. `vn git mirror list` lists configured Git remotes and marks the default. `vn git mirror pt <tag>` exports and pushes one tag.

```sh
vn git mirror list
vn git mirror push
vn git mirror push -prune
vn git mirror pt v1.0
```


`-prune` deletes remote branches and tags absent from the current Veins view. `-dry-run` previews the push, `-strict` fails when a ref cannot be exported, and `-no-force` disables force pushing. Git remotes are managed with `vn git remote add|list|remove` and are stored under `git.remote.<name>.*` in local configuration.

## Pull request workflow


A common workflow pushes a feature bookmark to a Git host, opens a pull request through the host, and reviews it in the normal way. `vn git fetch` imports the host’s new commits while preserving their Git SHAs. The contributor’s commits remain mapped to their original identities, so when the merge commit is exported, the host recognizes the pull request as merged. Squashing or rebasing instead of merging shows the pull request as closed rather than merged.

## Leaving Veins


`vn git export` followed by copying `.veins/git` to a normal `.git` directory produces a Git repository whose working tree matches the Veins working copy and whose history contains all exportable commits. No other conversion is required. Conflicted history is the one exception because Git cannot represent a commit whose tree contains an unresolved Veins conflict value.

The next page, [Command reference](./commands.md), gathers every command and option in one place.
