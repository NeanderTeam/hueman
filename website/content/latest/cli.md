# CLI

The live quick reference is the CLI itself:

```sh
hueman --help
hueman <command> --help
```

That covers globals, every subcommand, flags, and short examples. This page is
the longer guide (behavior and exit codes).

```text
hueman [--config PATH] init [--force]
hueman [--config PATH] [--var NAME=VALUE ...] list
hueman [--config PATH] [--var NAME=VALUE ...] status
hueman [--config PATH] [--var NAME=VALUE ...] set <palette> [--dry-run] [-v|--verbose] [--only NAME[,NAME...]]
hueman [--config PATH] [--var NAME=VALUE ...] sync [-q|--quiet]
```

## Global options

These go before the subcommand.

| Option | Effect |
|--------|--------|
| `--config PATH` | Config file (see [Configuration](configuration.md)) |
| `--version` | Print the installed version and exit |
| `--var NAME=VALUE` | Define or override a `vars:` value for `${NAME}` in path keys. Repeatable. Example: `hueman --var repo=~/dotfiles set <palette>`. Invalid form (no `=` or invalid name) exits 2 |

## `init`

Writes the packaged example config to the resolved config path
(`--config`, `HUEMAN_CONFIG`, or `~/.config/hueman/config.yaml`), creating
missing directories. The current working directory is never searched. Works
without an existing config. If the file already exists, exits 1 and leaves it
alone unless `--force`.

## `list`

Available palettes (packaged + `palette_dirs`), alphabetical. Without a config
file, lists packaged ones only.

## `set <palette>`

Renders every target, writes outputs, runs `reload` per target that actually
wrote, then `post_apply`. Persists the palette name in `state_file`. With
`state_sync`, publishes `{palette, revision}` (not on `--dry-run` or `--only`).

Default terminal output is a short summary such as
`Applied: <palette> (written: N, skipped: M, failed: K)` (or `Dry run: ...`).
In an interactive TTY without `--verbose`, a progress bar shows the current
target while work runs. Routine per-path success/skip lines stay hidden unless
`-v` / `--verbose` is set. Failures and unexpected skips remain visible.

| Flag | Effect |
|------|--------|
| `--dry-run` | No writes, no dirs, no real reload; prints a concise plan (use `-v` for paths and expanded `post_apply`) |
| `-v`, `--verbose` | Show each rendered path, reload command, and post-apply hook |
| `--only` | Only targets whose name matches (comma or `fnmatch` glob). Does not write state or run `post_apply`. No match → exit 1 |

A target that fails (template not found or raising a Jinja error, missing
palette key, invalid JSON, read or write error) is skipped with a warning that
names it. The rest continue and `set` exits 1.

`reload` and `post_apply` commands are stopped after 15 seconds; see
[Configuration](configuration.md).

## `status`

Active palette and, with `state_sync`, revisions and drift (`in sync`, `behind`,
`ahead`, `no remote state`, `remote unreachable`).

## `sync`

Pulls remote state and applies when the remote revision is higher. Meant for
shell startup (`-q`). No network / no `state_sync` → exit 0 with a notice. An
unknown placeholder in `reload`/`post_apply` yields the same clean
`Invalid config` error (exit 1, no traceback) and the revision does not
advance. If the remote palette cannot be loaded here (missing or invalid
file), `sync` warns, does not advance the revision, and exits 0. A target that
fails while applying makes `sync` exit 1.

## Exit codes (summary)

- Invalid config or palette (including undefined `${name}`) → 1; `sync` exits 0 when the remote palette cannot be loaded  
- Invalid `--var` form → 2  
- Target render/write error → 1  
- `reload_failure: error` and hook ≠ 0 → 1 (the rest still runs best-effort)  
- `reload_failure: warn` → 0 even if the hook fails  
