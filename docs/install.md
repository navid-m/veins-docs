---
title: Install
description: Build, install, configure, and verify the vn command.
---


Veins is written in Rust and builds with the stable toolchain. The project uses the 2024 edition, so a recent stable Rust release is required. The build produces one binary named `vn`, and that binary has no runtime dependency on Git, a database server, or a language runtime.

## Build from source


From the repository root, build and install the command with Cargo. Installing into the user binary directory makes `vn` available without changing the current directory.

```sh
cargo install --path veins
vn version
```


If you prefer to keep the build inside the checkout, run `cargo build --release` from the `veins` directory. The binary is written to `target/release/vn`, and a development build is available at `target/debug/vn` after `cargo build`. Copy the release binary somewhere on your `PATH` if you do not use `cargo install`.

The build uses pure Rust dependencies. On Linux, macOS, and Windows the same commands apply. The binary handles executable bits where the platform supports them, stores paths in a platform-neutral byte form, and converts them to local filesystem conventions during checkout.

## First configuration


Veins records an author name and email in every commit. Set them once in the user configuration, which is shared by all repositories.

```sh
vn cfg -global user.name "Your Name"
vn cfg -global user.email "you@example.com"
```


Repository-local settings can be written without `-global` after a repository exists. The author falls back to environment variables when no configuration is present, but explicit values make history portable and reproducible.

## Verify the installation


Run `vn version` to confirm that the binary starts. Inside a repository it also prints the short hash of the working-copy commit. Create a temporary repository to check write access and checkout behavior, then remove it when finished.

```sh
vn init /tmp/veins-check
cd /tmp/veins-check
printf 'hello\n' > hello.txt
vn desc -m "first change"
vn log
```


A repository can also be created in an existing directory with `vn init .`. If the directory already contains a repository, `vn init` verifies the format marker instead of overwriting it.

## Upgrading


Upgrading means replacing the `vn` binary. Repository data is versioned by the `.veins/format` marker, and the current format is `veins-store 1`. A binary refuses to open a repository with an incompatible format rather than guessing. Before replacing a production binary, run `vn fsck` on important repositories and keep a copy of the `.veins` directory if the repository contains work that has not been pushed elsewhere.

## Environment


Veins honours `NO_COLOR` to disable coloured output, and `FORCE_COLOR` to enable colour when output is redirected. `VN_FSYNC=1` forces durable pack and index writes; the default follows Git’s default and skips the extra synchronization. `VN_EDITOR`, `VISUAL`, and `EDITOR` choose an editor when configuration does not. `HOME` and platform configuration directories determine where global configuration and keys live.

The first repository is ready. Continue with [Quick start](./quickstart.md).
