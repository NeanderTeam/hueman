# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Bug Fixes

- Report non-UTF-8 palettes and patch files without a traceback (2a925f0)

### CI

- Deploy website to the home server (e789d05)

### Documentation

- Show contributors (95a9d88)
- Add review rules for the PR review bot (dfc6255)

## [0.4.0] - 2026-12-22

### Bug Fixes

- Space the updated date and refresh the latest docs date (f67ddf1)
- Fail only the target whose template raises (5993892)
- Read palettes and patch targets as utf-8 (b8cfa7c)
- Time out hung reload and post_apply commands (1042b8e)
- Bump the skill version when freezing docs (94522ab)
- Hide the inactive landing/docs view (d9942da)

### CI

- Bump actions/setup-python to v7.1.0 (5dcd83d)
- Bump actions/checkout to v7.0.1 (1ae8dac)
- Pin test runner to ubuntu-24.04 (a7e670d)

### Chore

- Sync main into dev after v0.3.1 (bdf7e6d)

### Documentation

- Bring the latest documentation in line with the code (7ae2914)
- Qualify what renders from the skeleton alone (96e31f0)
- Add a palette skeleton and document required sections (b8a332c)
- Add manual verification notes for YASB and Flow Launcher (766ae9c)
- Explain what to version with state_sync (418b126)
- Translate telegram example and config comments to English (c946ebc)
- Tighten landing copy (c202939)
- Translate windows examples to English (86062ea)
- Tighten wording in docs and readme (0be51f9)
- Add desktop screenshot to windows guide (949c197)
- Add posting, tuicr and sshub chips with GitHub links (dd0e3ff)
- Add yasb, flow launcher and telegram to windows guide (bc0bdc8)
- Add telegram theme sync example and commented targets (da3bd7c)

### Features

- **BREAKING:** Reject a shared section with missing keys (982fde7)
- Rename the shared color section to base (3aad9b3)
- Add neovim palette template for hueman.nvim (83025b8)
- Link tool chips and add posting, tuicr and sshub (2470faa)
- Redesign landing with demo reel and windows screenshot (cf55395)
- Add telegram attheme template (4a96746)
- Add yasb and flow launcher themes (95c726a)

### Testing

- Cover failed reload and post_apply in the set summary (dc12a1b)
- Cover utf-8 reads of palettes and patch targets (bf42802)

## [0.3.1] - 2026-11-05

### Documentation

- Set Open Graph image from stone palette logo (fb0e7d0)
- Freeze v0.3.0 documentation snapshot (9b9de6a)

### Release

- Set output UX, CLI help, and docs freeze automation (#108) (06cce6c)

## [0.3.0] - 2026-10-29

### CI

- Only cut a release when feat, fix or perf commits landed (c6c2d5e)

### Features

- Add product landing and English docs (ccc861d)

## [0.2.1] - 2026-10-29

### Documentation

- Sync the site changelog with the v0.2.0 release (a580c2a)

## [0.2.0] - 2026-10-29

### Bug Fixes

- Use a real newline in the starship ensure_after example (536a64c)
- Validate logging, mode, patch, post_apply and outputs in config (60a81b0)
- Harden palette names, config lookup and template rendering (#49) (ded6249)
- Report unknown placeholders as a clean error (#34) (7e91ea2)
- Log when a target is skipped for a missing palette section (#33) (2a90088)
- Fail early with a clean error on unknown placeholders (#31) (1d4ded3)
- Warn when marker_regex does not match the block it inserted (#30) (74a4558)
- Package newt_colors for whiptail palette (e6d0a6a)

### CI

- Add Dependabot for actions and pip (606acb4)
- Run pytest on a Python 3.9-3.13 matrix (adfad6a)
- Harden release workflow (env-passed outputs, SHA-pinned actions, ff-only sync-dev) (68b7507)

### Chore

- Skip merge commits in the changelog (0ad038a)
- Remove release.sh, releases are cut by the workflow (b0bf932)
- Make the roadmap issue template neutral (7c1e714)

### Documentation

- Freeze the v0.2.0 docs snapshot and sync the site changelog (b035527)
- Move the docs freeze procedure to CONTRIBUTING and drop website/README.md (8182ec7)
- Drop the deploy section from the website readme (360306f)
- Make the site deploy-ready (canonical, Open Graph, robots, deploy notes) (2e3c25f)
- Add update and uninstall instructions (a83ef61)
- Add security policy, contributing guide and PR template (6e98e91)
- Document retrying a failed publish (cdfb827)
- Bump skill version to 0.2.0 and sync website changelog (ed98e36)
- Correct palette_key claim, drop logging note, cover real errors in troubleshooting (e45d150)
- Unify palette count and neutral tone in example config (1324787)
- Document config validation errors (97722a6)
- Document hueman init in install, quickstart, CLI and agent guides (cb5ff92)
- Link the full documentation site from the README (#32) (9d0f641)
- Warn that symlinked outputs are replaced, not followed (#29) (10db85b)
- Add a Windows and WSL guide with example scripts (#28) (95d80ff)
- Make the README a general overview (#27) (59bc81d)
- Model versioned content and add-tool guide (5da3c53)
- Add generated project wiki (ee0c6bb)
- Add generated project wiki (394c85c)

### Features

- Add hueman init and ship example config as package data (7854f43)
- Package hueman for pip as hueman-cli (#36) (d9daeb8)
- Add vars substitution for output paths (#26) (695b8f2)
- Show release info and a per-version changelog (#24) (dd717b8)
- Add Termux colors template and proot guide (#25) (5884ae4)
- Add static documentation portal shell (#23) (853085f)

### Testing

- Skip the TOML check where tomllib is unavailable (8cc9a86)
- Cover the git timeout against a real hung remote (#35) (1fe2de0)

## [0.1.0] - 2026-10-16

### Bug Fixes

- Set initial tag so first release passes the tag pattern (a669a55)
- Fail cleanly on invalid palette or config YAML instead of tracebacks or silent acceptance (df09017)
- Skip targets with missing palette keys and exit non-zero (1b6f4c1)
- Report written only when an output was actually written (3b06d65)
- Make marker splice idempotent (6d6536f)
- Align qutebrowser hint colors with legacy theme (8143d34)

### Build

- Add git-cliff config and release script (5edf624)

### CI

- Rename develop branch to dev (22f7853)
- Add changelog and release workflows (b062579)

### Chore

- Skip changelog bot commits in changelog (de8ebfc)
- Add roadmap issue template (a11c066)
- Ignore local harness files (0eb7a5d)
- Import hueman baseline (4a33753)

### Documentation

- Add MIT license (e57fa11)
- Document using hueman with a dotfiles repo (e727d72)
- Document skip_unless_path_exists in example (edb0c41)

### Features

- Abstract StateSource with registry and file backend (cf28212)
- Add sync command and drift-aware status (cf1bbcd)
- Store active palette in orphan hueman-state branch (ff46436)
- Record reload exit codes and add configurable reload failure policy (974228f)
- Write files atomically and fail cleanly on invalid JSON or missing template (edac82c)
- Add skip_unless_path_exists guard (2ab1eff)
- Add windhawk taskbar colors template (f28f208)
- Substitute {name} and {dotted.key} in hook commands (2e37b1a)
- Add --only target filter to set (709cdf9)
- Package k9s and lazydocker templates (01a7d62)
- Package custom and qutebrowser userstyle templates (e65cbbd)
- Resync templates from legacy theme dir (f3abd91)

### Refactor

- Headers reference hueman set (390855a)
- Header says generated by hueman (c507d34)

### Testing

- Cover reload exit codes, failure policy and write OSError handling (a0fe57c)
- Cover render modes, patch strategies and palette/template precedence (2dd321a)
- Isolate HOME and cover state persistence, reload failure and CLI errors (37216cb)
- Marker accepts old and new generated header (41813c9)
- Assert a second full set run changes no file (3878eae)
- Cover skip_unless_path_exists guard (e7c39bb)
- Cover missing palette keys skipping only that target (a322d2a)
- Require return value to reflect real writes (427a10e)
- Default real config path to hueman config dir (0ca2742)
- Cover marker splice idempotence (f610398)
- Cover placeholder substitution in hook commands (a93fb72)
- Cover --only target filter for set (844cfab)
- Validate real config targets resolve and render (01f2a6b)


