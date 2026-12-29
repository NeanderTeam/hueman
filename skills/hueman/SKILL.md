---
name: hueman
description: "Operate hueman, a Python CLI (`hueman`): one palette, every tool — apply one theme across the apps declared in the user's config. Use when the user mentions hueman or asks to apply, switch, inspect or sync a hueman theme, to find out why a hueman target was skipped, or to add a template, target or palette to a hueman setup. Do NOT use when hueman is not mentioned, or when the user only wants some colors in a one-off config file."
license: MIT
metadata:
  version: "0.4.0"
  compatible-with:
    hueman: ">=0.4.0"
---

# hueman

**One palette. Every tool.** hueman applies one theme across the apps declared in the user's own `hueman.config.yaml` (packaged palettes under `hueman/palettes/<name>.yaml`, templates under `hueman/templates/`). It is not a dotfile manager: it installs, links and versions nothing, and it never guesses paths. This skill teaches you to operate it safely. The installed `hueman` CLI is the authority for syntax; this file is only guidance.

Versioning: this file is versioned by the git tag of the hueman repo (`skills/hueman/SKILL.md` at tag `vX.Y.Z`). `metadata.version` is the hueman release it describes. If a flag or message here disagrees with the installed tool, trust the tool and say so.

## Learn the CLI from the tool

Do not guess flags or subcommands. Run:

```sh
hueman --help
hueman <subcommand> --help
```

Do not assume a `hueman` binary is on `PATH`: check with `hueman --version` or `command -v hueman`; from a source checkout, run `python3 -m hueman` instead. `--config <path>` is a global option and goes before the subcommand. Always pass it explicitly; the implicit order is `--config`, `$HUEMAN_CONFIG`, `~/.config/hueman/config.yaml` (the current directory is never searched).

Subcommands at the time of writing: `init`, `list`, `status`, `set <palette> [--dry-run] [-v] [--only NAME[,NAME]]`, `sync [-q]`. If `--help` shows others, use the help text.

## Standard sequence

```sh
hueman --config CFG init                      # write the example config (refuses to overwrite without --force)
hueman --config CFG list                      # palettes, read-only
hueman --config CFG status                    # active theme, outputs found on disk
hueman --config CFG set PALETTE --dry-run     # plan, writes nothing
hueman --config CFG set PALETTE               # real apply
```

1. Run `list` and `status` first. They are read-only.
2. Run `set ... --dry-run` and show the concise summary (`Dry run: ... written/skipped/failed`). Use `-v` when the user needs every path and expanded `post_apply` lines.
3. Run the real `set` only after the user explicitly approves that plan. `set` writes outside the repo: every `outputs` path, the `state_file` (default `~/.config/hueman/current`), and runs `reload`/`post_apply` shell commands.
4. `sync` also writes outside the repo (it applies a remote palette). Ask first. Without `state_sync` configured it only warns and exits 0. If the remote palette cannot be loaded locally (`could not be loaded`), it warns, does not advance the revision and exits 0. Palette names are limited to letters, digits, `.`, `_`, `-`.
5. Report the exit code. Exit 1 means a config problem or at least one target failed, even if other targets were written.

`--dry-run` writes nothing, creates no directories, runs no `reload`, saves no `state_file`, publishes no state. With `-v` it also prints each path and the `post_apply` commands that would run.

`--only a,b` (or repeated `--only`) limits `set` to targets by name or `fnmatch` glob. It does NOT save the `state_file`, does NOT run `post_apply`, does NOT publish state. It is a partial re-render: use it to test one target, never to "switch theme". If nothing matches, exit 1 and the valid names are printed.

## Safety rules

- Dry-run first, always. Show the summary; use `-v` for paths. Never run a real `set` or `sync` without explicit approval.
- Never write real user paths, secrets or machine-specific config into the hueman repo. Use the packaged example (`hueman init`) or a temp fixture, and keep the real config where the user keeps it.
- Never add hostname/environment detection or per-tool Python branches. Tool-specific logic lives in YAML + Jinja.
- `mode: patch` never creates a file: a missing output is skipped (visible with `-v`), not an error. Tell the user instead of creating the file yourself.
- `reload` (per target, only after an effective write) and `post_apply` (once, at the end of a full `set`) are best-effort shell commands (`sh -c`). A failure logs a warning and does not stop the rest, unless `reload_failure: error`, which makes the exit code 1. Never treat them as validation.
- Do not promise that `--only` persists state or that patch creates files.
- If you change the repo, follow its conventions: Conventional Commits, no hand edits to `CHANGELOG.md`.

## Known sharp edges

- The shared color section is `base`, with nine keys: `background`, `background_alt`, `foreground`, `primary`, `secondary`, `alert`, `success`, `warning`, `muted`. A palette may omit it, but an incomplete one stops `set` with `Invalid palette ... is missing required keys` (exit 1, nothing written). The name `base` is reserved for this.
- `polybar` is the deprecated name of `base`. It still works and logs one deprecation warning. Use `base` in new palettes and configs.
- Palettes and patched files must be UTF-8. On a decoding error, `set` names the file and exits with code 1. An invalid palette stops the run before any writes. An invalid patch file stays unchanged and other targets still run.
- `reload` and `post_apply` commands are stopped after 15 seconds (exit 124). Without `-v` a background process that keeps stdout or stderr open also times out; redirect its output.
- A Jinja error in one template (`template error`) fails that target only; the others are still written and the exit code is 1.
- Unknown `palette_key`: if the target's `palette_key` is not a top-level section of the palette, the target is skipped with a WARNING `... palette has no '<key>' section; skipped` (exit 0, not an error). Compare it with the palette's top-level keys.
- Bad `{section.key}` placeholder in `reload` or `post_apply` is a clean `Invalid config: unknown placeholder ...` error (exit 1, no traceback), raised before anything is written (no outputs, no `state_file`, no reload); it also applies under `--dry-run`. `sync` reports the same clean error (exit 1) and does not advance the revision. With `--only`, only the selected targets' `reload` is validated. `{name}` and `{palette}` are always valid; shell `${VAR}` is left alone.
- Non-idempotent `regex_splice`: if `marker_regex` (or the `marker_begin`/`marker_end` pair) does not match the file, the rendered block is appended at the end. If the appended block then still does not match the marker, every run appends another copy. Verify the marker matches an existing block, and use `(?m)` when anchoring with `^`/`$`.
- Missing template variables render as empty text, not an error, unless the template computes with them. Missing `extra_vars` paths or `json_scheme_upsert` keys skip that target and make the exit code 1.
- Targets are skipped without error when `skip_unless_path_exists` or `skip_if_missing_parent` is not satisfied.

## Diagnosing a skipped target

1. Re-run `set PALETTE --dry-run -v --only TARGET` and read the WARNING/INFO lines (`skipped`, `does not exist`, `not found`, `template ... not found`, `template error`, `lacks required key`).
2. No line at all: suspect `palette_key` (sharp edge above).
3. Check that the output exists (patch mode) and that `skip_*` conditions hold.
4. Check template names against `template_dirs` (user dirs win) and the packaged `hueman/templates/`.
5. Report the config path used, the exact output, and the exit code. Do not retry blindly with a real `set`.

## Adding a template, target or palette (locally)

- Keep user additions outside the repo: a directory in `template_dirs` / `palette_dirs` of the user's config. User files win over packaged ones with the same name. Packaging upstream is optional.
- Template: a `.j2` file that sees only the palette section named by `palette_key`, plus `theme_name` and `extra_vars`. Filters: `contrast`, `is_dark`. Use `jinja_delimiters` if the target format already uses `{{ }}`.
- Target: an entry under `targets:` with `template`, `palette_key`, `mode` (`overwrite` default, or `patch`), explicit `outputs`. Copy a working target from the config written by `hueman init` instead of inventing keys.
- Palette: copy a packaged YAML and change values only; keep the keys templates read. For `base` alone, start from `examples/palettes/skeleton.yaml` in a source checkout. Confirm it appears in `list`.
- Validate with `set PALETTE --dry-run --only NEWTARGET`, show the paths, then get approval for the real run.

## When not to use this skill

- The user did not mention hueman or its theming workflow.
- The user wants colors in a single config once (edit that file directly).
- The user asks about a different theming tool or a dotfile manager.
