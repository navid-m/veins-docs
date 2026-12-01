---
title: Configuration
description: Set user identity, editor, pager, log limits, merge behaviour, remotes, and environment options.
---


Configuration has two scopes. Repository configuration lives in `.veins/config` and is read and written with `vn cfg`. User configuration is shared by every repository and is selected with `-global`. With no arguments, `vn cfg` lists the current scope.

```sh
vn cfg -global user.name "Your Name"
vn cfg -global user.email "you@example.com"
vn cfg -global editor "code --wait"
vn cfg log.default_amount 30
vn cfg merge.adjacent merge
vn cfg -unset log.default_amount
```


`vn cfg -global` writes to the user configuration file. On this implementation the path is `$HOME/.local/config/veins/veins.toml`. Repository configuration is plain key and value text with comments beginning with `#`. Nested TOML sections are read for the global file, and dotted keys are accepted.

`vn cfg -d` prints the default values without reading the repository. `vn cfg -d -i` also prints internal keys such as `bookmark.current`, `promisor`, and remote URL, key, and pin entries.

## Identity


The author name and email come from repository configuration first, then user configuration, then the environment. Setting `user.name` and `user.email` once in the global scope is enough for normal use. The fallback variables are `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `USER`, and `EMAIL`. Every commit records both an author and a committer signature with a timestamp.

## Editor and pager


The editor is read from repository or global `editor`, then `core.editor`, then `VN_EDITOR`, `VISUAL`, and `EDITOR`. The pager is read from `pager` or `core.pager` and falls back to `less -R`. Setting either value to an empty string restores the fallback behaviour. `vn edit` opens files in the configured editor, and message editing during interactive commands uses the same resolution order.

## History and merge settings


`log.default_amount` controls how many commits `vn log` shows when no explicit limit is given. The default is twenty.

`merge.adjacent` controls whether adjacent changed hunks with no unchanged line between them conflict. The default value `strict` treats them as conflicting; `merge` relaxes the rule. This setting is read when a merge or rebase runs.

`rename.autodetect` controls similarity-based rename detection during snapshots. The default `similar` records added and deleted paths with at least sixty percent similarity. `off` records only explicit `vn mv` moves and exact content matches.

Resolution memory is always recorded in `.veins/resolutions/` for exact conflicts. There is no separate enable switch in the current implementation; stored resolutions are reused automatically during merge and rebase. Conflict resolutions are local and are not pushed.

## Remotes and promise settings


Remote configuration uses `remote.<name>.url`, `remote.<name>.key`, and `remote.<name>.tls-pin`. The active remote is selected from `remote.current`, then `remote.default`, then `o`, then the first configured remote. A lazy clone records its promisor remote in `promisor`, and reading a missing promised chunk fetches it from that remote.

Git mirror configuration uses `git.remote.<name>.*` and the default `git.mirror` key. Git mirror commands choose `git.mirror`, then `origin`, then the only configured Git remote when no remote is named.

## Environment


`NO_COLOR` disables coloured output, and `FORCE_COLOR` enables it when output is redirected. `TERM=dumb` also disables colour. `VN_FSYNC=1` forces durable pack and index writes; without it, pack writes follow the same default as Git and skip the extra synchronization. `VN_EDITOR` participates in editor selection, and `HOME` determines the location of the global configuration file and user keys. `TZ` affects how dates are displayed in local output but commit timestamps are stored as Unix seconds and UTC offsets.

## Configuration is not tracked


Local configuration is never part of commit history. The `.veins/config` file is not snapshotted, and remotes, keys, pins, and editor choices stay on the machine that set them. This makes a repository portable without leaking host-specific paths or credentials. If a setting must be shared with collaborators, document it in the project and let each contributor set it locally.

The next page, [Repository internals](./internals.md), explains the directory layout and storage model behind these settings.
