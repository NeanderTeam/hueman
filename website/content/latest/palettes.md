# Palettes

YAML under `hueman/palettes/` (packaged) and `palette_dirs` (custom). The palette
name is the file stem and only allows letters, digits, `.`, `_`, and `-`
(must start with a letter or digit, no `..`): paths like `/abs/x` or `../x` are
rejected before touching disk.

## Precedence

Custom by name wins over packaged.

## Common sections

- `meta` — human-readable name  
- `kitty` — full terminal (ANSI, cursor, tabs, …); also used by Termux, WezTerm, and Neovim  
- `base` — shared UI colors; most templates read this  
- `tmux`, `pi` (with `pi.vars`), and `omp` — one per tool  

Templates only see the section for their `palette_key` (plus `theme_name` and
`extra_vars`).

## The `base` section

`base` holds nine shared colors. A palette may omit the whole section, but when
it is there all nine keys are required:

| Key | Typical use |
|-----|-------------|
| `background` | main background |
| `background_alt` | panels / elevated |
| `foreground` | text |
| `primary` | main accent |
| `secondary` | secondary accent |
| `alert` | error / critical |
| `success` | ok |
| `warning` | warning |
| `muted` | secondary text |

A missing key stops `set` before anything is written (exit 1):

```text
ERROR: Invalid palette <path>: section 'base' is missing required keys: primary, muted
```

### Deprecated name: `polybar`

`base` used to be called `polybar`. The old name still works in both
directions: a palette with `polybar:` satisfies `palette_key: base`, and a
palette with `base:` satisfies `palette_key: polybar`, `polybar.*` paths in
`extra_vars`, and `{polybar.primary}` placeholders. Using it logs one warning
per run:

```text
WARNING: 'polybar' is deprecated and will be removed in a future release; use 'base'
```

To migrate, rename the section in your palettes and replace `polybar` with
`base` in your config. If a palette defines both, each name keeps its own
values. The `polybar` tool and its template are still supported; only the
section name changed.

Which template reads which section: [Packaged templates](targets.md).

## Add your own

[Add a palette](guides/add-a-palette.md).
