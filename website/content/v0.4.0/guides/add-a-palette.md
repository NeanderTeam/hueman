# Add a palette

A palette is a YAML file of color sections. hueman lists and loads by
**file name** (without `.yaml`). The name may only contain letters, digits,
`.`, `_`, and `-`, and must start with a letter or digit (no `..`, `/`, or
spaces); `hueman set` rejects anything else with `Invalid palette name`
(exit 1).

## Start from the skeleton

The skeleton has a name and the nine [`base` keys](../palettes.md). In a source
checkout it is `examples/palettes/skeleton.yaml`. With a pip or pipx install,
copy it from here:

```yaml
# hueman palette skeleton: copy it to <palette_dir>/<name>.yaml and edit.
# Colors are quoted 6-digit hex; an unquoted # starts a YAML comment.
meta:
  name: skeleton  # label; use your file name

base:
  background: "#1a1a1a"      # main background
  background_alt: "#2a2a2a"  # panels and elevated surfaces
  foreground: "#e0e0e0"      # text
  primary: "#89b4fa"         # main accent
  secondary: "#94e2d5"       # secondary accent
  alert: "#f38ba8"           # errors
  success: "#a6e3a1"         # ok
  warning: "#f9e2af"         # warnings
  muted: "#7f849c"           # secondary text
```

1. Save it as `~/dotfiles/theme/palettes.custom/my-theme.yaml` (UTF-8), then
   set `meta.name` and your colors.
2. Declare the directory in your config:

```yaml
palette_dirs:
  - "~/dotfiles/theme/palettes.custom"
```

3. `hueman --config <config> list` should show `my-theme`.
4. `hueman --config <config> set my-theme --dry-run` reports targets that would
   be skipped or fail. Run it without `--dry-run` to apply.

If the name matches a packaged palette, **the custom one wins**.

## Required and optional sections

The `base` section may be omitted as a whole, but when it is there all nine keys
are required. Templates that use `palette_key: base` and take no `extra_vars`
render completely from the skeleton.

The other sections are per tool. You need one only if your config has a target
that reads it. To write one, copy it from a
[packaged palette](https://github.com/NeanderTeam/hueman/tree/main/hueman/palettes)
and change the values.

### Targets with a per-tool `palette_key`

Without the section, the target is **skipped**: nothing is written (an existing
output keeps its old colors), its `reload` does not run, a
`palette has no '<key>' section; skipped` warning is logged, and `set` still
exits 0.

| Section | Packaged templates that are skipped without it |
|---------|------------------------------------------------|
| `kitty` | `kitty.conf.j2`, `nvim_hueman_palette.lua.j2`, `nvim_nightfox_theme.lua.j2`, `termux_colors.properties.j2`, `wezterm_colors.lua.j2` |
| `tmux` | `tmux.conf.j2` |
| `pi` | `pi_theme.json.j2` |
| `omp` | `omp.omp.json.j2` |

### `base` targets that borrow from another section

These targets use `palette_key: base` and can also take colors from another
section through `extra_vars`. With the paths below and a skeleton palette, the
target **fails**: nothing is written for it, the other targets still run, and
`set` exits 1 with `lacks required key`.

| Template | `extra_vars` paths | Without the `extra_vars` entry |
|----------|--------------------|--------------------------------|
| `flowlauncher_theme.xaml.j2` | `kitty.*` | written with an empty color |
| `opencode_theme.json.j2` | `kitty.*` | written with empty colors |
| `posting_theme.yaml.j2` | `pi.vars.elevatedBg` | written with an empty color |
| `yasb_root.css.j2` | `kitty.*` | written with empty colors |
| `telegram.attheme.j2` | `kitty.*` | fails with a `template error` |

To keep such a target without adding the section, point its `extra_vars` at
`base` keys instead, for example `border_active: base.primary`.

### Other references

- A `json_scheme_upsert` patch reads `kitty`. Without the section it fails
  (exit 1), or is skipped if the target also sets `palette_key: kitty`.
- A `reload` or `post_apply` placeholder such as `{kitty.color4}` makes `set`
  exit 1 with `unknown placeholder` before anything is written.

In the config written by `hueman init`, the active `kitty` target is therefore
skipped, and `starship` is patched if `~/.config/starship.toml` already exists.

Inside a per-tool section, a variable the template asks for and the palette does
not provide usually renders **empty**, with no error. It is a `template error`
only when the template computes with the value. Keep the same keys the packaged
palettes use.

## Upstream

To ship it: add the YAML under `hueman/palettes/` in a PR (`feat(palettes): …`).
No user paths or secrets.

## See also

- [Add support for a tool](add-a-tool.md)
- [Palettes](../palettes.md)
