# Targets and render

A **target** declares how a template (or patch) reaches one or more files.

## Common fields

| Field | Description |
|-------|-------------|
| `template` | `.j2` file name (searched in `template_dirs`, then packaged) |
| `palette_key` | Palette section injected into the Jinja context |
| `mode` | `overwrite` or `patch` |
| `outputs` | Explicit list of output paths |
| `reload` | Shell command after an effective write |
| `reload_failure` | Override `warn` \| `error` |
| `make_executable` | Set the executable bit |
| `skip_if_missing_parent` | Skip an output if its parent directory is missing |
| `skip_unless_path_exists` | Skip the whole target if any path is missing |
| `jinja_delimiters` | Alternate pair instead of `{{` `}}` |
| `extra_vars` | Name → dotted palette path map |
| `patch` | Patch spec when `mode: patch` |

If `palette_key` is not a section of the palette, the target is skipped with a
WARNING line `... palette has no '<key>' section; skipped` and no error
(exit 0). A missing template variable renders empty, unless the template
computes with it or reads an attribute of it.

A target fails when its template is not found, raises a Jinja error
(`template error`) or attempts a blocked operation, when an `extra_vars` path or
a key needed by `json_scheme_upsert` is missing, when the file to patch is not
valid JSON, or on a read or write error. hueman logs a warning, continues with
the other targets and exits 1.

### Output guards

- `skip_if_missing_parent: true` — skip each output whose parent directory does
  not exist.
- `skip_unless_path_exists: PATH | [PATH, ...]` — skip the whole target (no
  write, no reload) unless every path exists. Example: only touch the Windhawk
  JSON if `/mnt/c/Windows/System32/schtasks.exe` exists.

A target's `reload` only runs if at least one output was actually written
(never on `--dry-run`). It is stopped after 15 seconds and counts as failed; see
[Configuration](configuration.md).

## Overwrite

Generates the full file. Atomic write (temp + `fsync` + replace). Creates
parents unless `skip_if_missing_parent`.

## Patch

Does not create new files. Both strategies read the existing file as UTF-8.
If decoding fails, `set` names the file and leaves it unchanged. The target
fails, other targets still run, and `set` exits with code 1.

- `regex_splice` — block via `marker_regex` or `marker_begin`/`marker_end`,
  with optional `replacements` and `ensure_after`. With `marker_regex`, if
  there is no match and no `insert_after_section_regex` (or its regex also
  misses), the block is appended at the end; repeating `set` duplicates it if
  the regex does not recognize the inserted block (hueman warns: the problem is
  your `marker_regex`, not a missing anchor)  
- `json_scheme_upsert` — a color scheme inside a JSON file, such as Windows
  Terminal's `settings.json`, built from the `kitty` section without a template  

## Packaged templates

Each `.j2` under `hueman/templates/` expects a specific palette section. `—` in
notes means nothing extra. `polybar` is a deprecated alias of `base`
(see [Palettes](palettes.md)).

| Template | Tool | `palette_key` | Notes |
|----------|------|---------------|-------|
| `atuin_theme.toml.j2` | atuin | `base` | — |
| `bottom_theme.toml.j2` | bottom | `base` | — |
| `bspwm_colors.conf.j2` | bspwm | `base` | — |
| `claude_statusline.sh.j2` | Claude Code status line | `base` | — |
| `dunst_colors.conf.j2` | dunst | `base` | — |
| `fzf_opts.j2` | fzf | `base` | — |
| `fzf_theme.j2` | fzf (loader) | — | Does not read palette variables |
| `flowlauncher_theme.xaml.j2` | Flow Launcher | `base` | `extra_vars`: `border_active: kitty.active_border_color`. See [Windows and WSL](guides/windows.md) |
| `herdr_theme_custom.toml.j2` | herdr | `base` | — |
| `k9s_theme.yaml.j2` | k9s | `base` | — |
| `kitty.conf.j2` | kitty | `kitty` | — |
| `lazydocker_theme.yml.j2` | lazydocker | — | Does not read palette variables |
| `leaf_theme.toml.j2` | leaf | `base` | — |
| `newt_colors.j2` | newt / whiptail | `base` | — |
| `nvim_hueman_palette.lua.j2` | Neovim ([hueman.nvim](https://github.com/NeanderTeam/hueman.nvim)) | `kitty` | Writes only the color table, as a Lua module; the plugin provides the highlights |
| `nvim_nightfox_theme.lua.j2` | Neovim (nightfox) | `kitty` | — |
| `omp.omp.json.j2` | oh-my-posh | `omp` | `jinja_delimiters: ["[[", "]]"]`: JSON already uses Go `{{ }}` |
| `opencode_theme.json.j2` | opencode | `base` | Needs `extra_vars`: `active_border_color`, `inactive_border_color`, `color4`, `color5`, `color13`. Source is up to you; the `kitty` section has them |
| `pi_theme.json.j2` | pi | `pi` | Reads full `pi.vars` |
| `polybar_colors.ini.j2` | polybar | `base` | — |
| `posting_theme.yaml.j2` | posting | `base` | `extra_vars`: `panel: pi.vars.elevatedBg` |
| `qutebrowser_github.user.js.j2` | qutebrowser (GitHub userstyle) | `base` | — |
| `qutebrowser_google.user.js.j2` | qutebrowser (Google userstyle) | `base` | — |
| `qutebrowser_hteam.user.js.j2` | qutebrowser (hteam userstyle) | `base` | — |
| `qutebrowser_theme.py.j2` | qutebrowser | `base` | On Windows: see [Windows and WSL](guides/windows.md) |
| `rofi_theme.rasi.j2` | rofi | `base` | — |
| `sshub_theme.toml.j2` | sshub | `base` | — |
| `starship_block.toml.j2` | starship | `base` | Meant for `patch`; see `hueman/data/hueman.config.example.yaml` (or `hueman init`) |
| `telegram.attheme.j2` | Telegram (Android cloud theme) | `base` | `extra_vars`: `bg0h`, `bg2`, `blu`, `pur`, `aqu` (from `kitty`). See [Windows and WSL](guides/windows.md#telegram) |
| `termux_colors.properties.j2` | Termux | `kitty` | See [Termux and proot](guides/termux.md) |
| `tmux.conf.j2` | tmux | `tmux` | — |
| `tuicr_theme.toml.j2` | tuicr | `base` | — |
| `wezterm_colors.lua.j2` | WezTerm | `kitty` | See [Windows and WSL](guides/windows.md) |
| `windhawk_taskbar.json.j2` | Windhawk (taskbar) | `base` | See [Windows and WSL](guides/windows.md) |
| `yasb_root.css.j2` | YASB | `base` | `patch` of the `:root` block; `extra_vars`: `border_active`, `border_inactive`. See [Windows and WSL](guides/windows.md) |
| `yazi_theme.toml.j2` | yazi | `base` | — |
| `zen_theme.json.j2` | Zen Browser | `base` | — |

`palette_key` and `extra_vars` were checked by rendering each template against
`catppuccin-mocha`. Output paths are declared by each user.

Writing your own palette? [Add a palette](guides/add-a-palette.md) has a minimal
skeleton and says which sections are optional.

## Jinja filters

Templates run in a Jinja sandbox (no reach into Python internals like
`__class__`); a blocked operation fails that target cleanly. Still review
third-party templates before use.

- `contrast` — `#1a1a1a` or `#f5f5f5` from the color's luminance  
- `is_dark` — boolean with the same criterion  

## Extending

For tools that are yours or uncommon, use `template_dirs` in your config
instead of asking for packaged templates.


Step-by-step guide: [Add support for a tool](guides/add-a-tool.md).
Example with reload outside the process: [Termux and proot](guides/termux.md).
