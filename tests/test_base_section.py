"""The shared `base` palette section and its deprecated `polybar` alias."""

import logging
import sys
from pathlib import Path

import pytest
import yaml

from hueman.cli import Hueman, main
from hueman.engine.config import HuemanConfig
from hueman.engine.palettes import BASE_KEYS, DEPRECATION_MESSAGE, PaletteLoader

ROOT = Path(__file__).resolve().parent.parent / "hueman"
NINE = (
    "background", "background_alt", "foreground", "primary", "secondary",
    "alert", "success", "warning", "muted",
)


def section(color="#111111"):
    return {key: color for key in NINE}


def write_palette(tmp_path, data, name="pal"):
    (tmp_path / f"{name}.yaml").write_text(yaml.safe_dump(data))


def load(tmp_path, data):
    write_palette(tmp_path, data)
    return PaletteLoader(ROOT / "palettes", [tmp_path], logging.getLogger("hueman")).load("pal")


def deprecations(caplog):
    return [r for r in caplog.records if r.getMessage() == DEPRECATION_MESSAGE]


def write_config(tmp_path, extra):
    (tmp_path / "templates").mkdir(exist_ok=True)
    (tmp_path / "templates" / "t.j2").write_text("{{ primary }}\n")
    config = {
        "state_file": str(tmp_path / "state"),
        "palette_dirs": [str(tmp_path)],
        "template_dirs": [str(tmp_path / "templates")],
        **extra,
    }
    path = tmp_path / "hueman.config.yml"
    path.write_text(yaml.safe_dump(config))
    return path


def targets(tmp_path, key, **extra):
    return {
        name: {"template": "t.j2", "palette_key": key, "outputs": [str(tmp_path / name)], **extra}
        for name in ("one", "two")
    }


def test_required_keys():
    assert tuple(BASE_KEYS) == NINE


def test_old_palette_is_exposed_as_base_and_warns(tmp_path, caplog):
    palette = load(tmp_path, {"polybar": section()})
    assert palette["base"] == section()
    assert palette["polybar"] == section()
    assert len(deprecations(caplog)) == 1


def test_new_palette_is_exposed_as_polybar_without_warning(tmp_path, caplog):
    palette = load(tmp_path, {"base": section()})
    assert palette["polybar"] == section()
    assert not caplog.records


def test_both_sections_keep_their_own_values_and_warn(tmp_path, caplog):
    palette = load(tmp_path, {"base": section("#aaaaaa"), "polybar": section("#bbbbbb")})
    assert palette["base"]["primary"] == "#aaaaaa"
    assert palette["polybar"]["primary"] == "#bbbbbb"
    assert len(deprecations(caplog)) == 1


def test_palette_without_shared_section_is_not_required_to_have_one(tmp_path, caplog):
    assert load(tmp_path, {"kitty": {"color4": "#112233"}}) == {"kitty": {"color4": "#112233"}}
    assert not caplog.records


@pytest.mark.parametrize("name", ["base", "polybar"])
def test_missing_keys_are_named(tmp_path, caplog, name):
    broken = section()
    del broken["primary"], broken["muted"]
    with pytest.raises(SystemExit) as exc:
        load(tmp_path, {name: broken})
    assert exc.value.code == 1
    assert f"section '{name}' is missing required keys: primary, muted" in caplog.text


@pytest.mark.parametrize("value", [None, "#111111", []])
def test_section_must_be_a_mapping(tmp_path, caplog, value):
    with pytest.raises(SystemExit):
        load(tmp_path, {"base": value})
    assert "section 'base' must be a mapping" in caplog.text


@pytest.mark.parametrize("palette_name,config_name", [("base", "polybar"), ("polybar", "base")])
def test_alias_works_in_both_directions_and_warns_once(tmp_path, caplog, palette_name, config_name):
    write_palette(tmp_path, {palette_name: section("#abcdef")})
    path = write_config(tmp_path, {
        "targets": targets(tmp_path, config_name, reload="true {%s.primary}" % config_name),
        "post_apply": [
            "echo {%s.primary} > %s" % (config_name, tmp_path / "post"),
        ],
    })
    assert Hueman(HuemanConfig(path)).set_theme("pal") == []
    for out in ("one", "two", "post"):
        assert (tmp_path / out).read_text() == "#abcdef\n"
    assert len(deprecations(caplog)) == 1


@pytest.mark.parametrize("extra", [
    {"targets": {"one": {"template": "t.j2", "palette_key": "polybar", "outputs": []}}},
    {"targets": {"one": {"template": "t.j2", "palette_key": "base", "outputs": [],
                         "extra_vars": {"x": "polybar.primary"}}}},
    {"targets": {"one": {"template": "t.j2", "palette_key": "base", "outputs": [],
                         "reload": "true {polybar.primary}"}}},
    {"targets": {}, "post_apply": ["true {polybar.primary}"]},
    {"targets": {"one": {"mode": "patch", "outputs": [],
                         "patch": {"strategy": "json_scheme_upsert", "palette_section": "polybar"}}}},
])
def test_every_config_use_of_the_alias_warns(tmp_path, caplog, extra):
    write_palette(tmp_path, {"base": section()})
    Hueman(HuemanConfig(write_config(tmp_path, extra))).set_theme("pal", dry_run=True)
    assert len(deprecations(caplog)) == 1


def test_migrated_setup_does_not_warn(tmp_path, caplog):
    write_palette(tmp_path, {"base": section()})
    path = write_config(tmp_path, {
        "targets": targets(tmp_path, "base"), "post_apply": ["true {base.primary}"],
    })
    Hueman(HuemanConfig(path)).set_theme("pal")
    assert not deprecations(caplog)


def test_cli_reports_missing_keys_without_traceback(tmp_path, monkeypatch, capsys, caplog):
    write_palette(tmp_path, {"base": {"background": "#000000"}})
    path = write_config(tmp_path, {"targets": targets(tmp_path, "base")})
    monkeypatch.setattr(sys, "argv", ["hueman", "--config", str(path), "set", "pal"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 1
    assert "missing required keys" in caplog.text
    assert "Traceback" not in capsys.readouterr().err
    assert not (tmp_path / "one").exists()
    assert not (tmp_path / "state").exists()


def test_sync_skips_a_palette_with_missing_keys(tmp_path, caplog):
    write_palette(tmp_path, {"base": {"background": "#000000"}})
    state = tmp_path / "shared.yaml"
    state.write_text("palette: pal\nrevision: 3\n")
    path = write_config(tmp_path, {
        "targets": targets(tmp_path, "base"),
        "state_sync": {"type": "file", "path": str(state)},
    })
    hueman = Hueman(HuemanConfig(path))
    assert hueman.sync() == (0, "unknown-palette")
    assert hueman.local_revision() is None
    assert "missing required keys" in caplog.text


@pytest.mark.parametrize("path", sorted((ROOT / "palettes").glob("*.yaml")), ids=lambda p: p.stem)
def test_packaged_palettes_use_base(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert "polybar" not in data
    assert set(data["base"]) >= set(NINE)


def test_example_config_uses_base():
    text = (ROOT / "data" / "hueman.config.example.yaml").read_text()
    assert "palette_key: polybar" not in text
    assert "palette_key: base" in text
