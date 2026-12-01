---
title: Remotes and collaboration
description: Configure native remotes, clone, fetch, pull, push, authenticate, serve, and control access.
---


Veins uses its own native protocol under the `veins://` scheme. A repository can also be cloned from a local `file://` path or from an `ssh://` URL. Remotes are stored in repository configuration and are managed with `vn remote`.

```sh
vn remote add origin veins://example.com:7419/alice/demo
vn remote list
vn remote set-url origin veins://example.com:7419/alice/demo
vn remote remove origin
```


`vn remote set-url` can also replace the key or pin for an existing remote. An empty `-key:` or `-pin:` value clears that setting. Remotes are local configuration; they are not part of commit history and are not pushed.

## The active remote


Commands that can talk to more than one remote use the active remote when none is named. The active remote is chosen from `remote.current`, then `remote.default`, then `o`, then the first configured remote. A native clone records its source as remote `o` and sets `remote.default = o`, so `vn push` works immediately after cloning.

## Cloning


`vn clone` fetches history over the native protocol, records the source as remote `o`, and checks out the default branch. The `-blobs` option controls how much file content is fetched initially. `head` fetches the chunks needed for the checked-out commit, `none` fetches no file content and promises every chunk, and `all` fetches every chunk in history.

```sh
vn clone veins://example.com:7419/alice/demo
vn clone -blobs:none veins://example.com:7419/alice/demo
vn clone -pin:<sha256> veins://example.com:7419/alice/demo
```


A clone can pin the server certificate with `-pin:<sha256>` or trust it on first use with `-autopin`. Without an explicit key, the key stored by `vn auth use` is used when available.

A lazy clone stores promised chunks rather than every file body. Reading a promised chunk triggers a fetch from the promisor remote. History commands that do not need file content continue to work while offline; commands such as checkout, diff, and merge fail with an error naming the missing object if the promisor is unreachable.

## Fetching and pulling


`vn fetch` downloads new history and chunks from the active remote or a named remote. It updates remote-tracking refs without moving local bookmarks, so it is safe to run while you are editing. `vn pull` fetches and then fast-forwards the current bookmark, checking out the result.

```sh
vn fetch
vn fetch origin
vn pull
vn pull -merge
```


`vn pull` refuses to run when the working copy has uncommitted changes or unresolved conflicts. If the local and remote histories have diverged, plain `pull` reports the divergence and leaves the repository unchanged. Use `vn merge` or `vn rebase` to combine the work, or `vn pull -merge` to merge automatically.

`vn pl` is an alias for `pull`. `vn gg` fetches the active remote without arguments and clones when given a URL.

## Pushing


`vn push` sends a bookmark and the objects it needs to the remote. Without a bookmark name it pushes the current bookmark, and without a remote it uses the active remote. Tags reachable from the pushed bookmark are sent as well.

```sh
vn push
vn push origin
vn push origin feature
```


A push requires the `write` role. Conflicted commits are rejected by default because a remote that stores a conflict is not the same as a resolved remote branch. Resolve the conflict first, or push a descendant that contains the resolution.

`vn bmk rm <name> -push` and `vn tag rm <name> -push` delete the corresponding ref from the active native remote using a compare-and-delete protocol. If the remote ref has moved since it was fetched, the delete is rejected.

## Authentication and TLS


Native authentication uses Ed25519 keys in the protocol itself, independent of SSH accounts or TLS client certificates. Keys are managed with `vn key`, and `vn auth` records which key should be used for a host or URL.

```sh
vn key generate work
vn key list
vn auth use work
vn auth use work example.com:7419
vn whoami origin
```


A remote can select a key with `remote.<name>.key`. The default key name is `default`. Private keys are stored in the user key directory and are not written to repositories, configuration files, logs, or error messages. On POSIX systems a private key that is readable or writable by other users is refused.

A `veins://` connection uses TLS 1.3. The client validates the server certificate against the system trust store or against a pinned fingerprint. `-autopin` stores the certificate on first use and later connections fail if it changes. `vn whoami` reports the role and key fingerprint granted by the server.

## Serving repositories


`vn serve` has a standard-input mode and a TLS listening mode. Standard-input mode serves one repository and is used by SSH and local transports. Listening mode serves every repository under a root directory over TLS.

```sh
vn serve -stdio /srv/veins/alice/demo
vn serve -listen 0.0.0.0:7419 -root /srv/veins -tls-cert cert.pem -tls-key key.pem
vn serve -listen 0.0.0.0:7419 -root /srv/veins -tls-cert cert.pem -tls-key key.pem -quota 1000000000
```


The `-quota` option limits stored pack and index bytes per top-level namespace. Server repositories have a ref table but no working copy, and they must be compacted and checked like any other store.

## Access control


Each served repository reads access policy from its own `.veins/access` file. A key can have the `read` or `write` role, and a repository can allow anonymous reads. There are no accounts, passwords, groups, or per-path permissions. A reader can read all history, all refs, and all content in the repository.

```sh
vn access add -role write -key ed25519:<public-key> -name laptop
vn access add -role read -key ed25519:<public-key> -name ci
vn access anonymous on
vn access list
vn access remove laptop
```


The access file is managed on the server machine. No native protocol message can change it, so a write key cannot grant itself access. If the file has any syntax error or duplicate key, the server refuses to serve the repository rather than applying a partial policy.

The next page, [Git interoperability](./git.md), covers importing and exporting Git history.
