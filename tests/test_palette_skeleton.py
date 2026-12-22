"""The skeleton palette in examples/ and its inline copy in the guide."""

import logging
import re
from pathlib import Path

import yaml

from hueman.engine.palettes import BASE_KEYS, PaletteLoader

ROOT = Path(__file__).resolve().parent.parent
SKELETON = ROOT / "examples" / "palettes" / "skeleton.yaml"
GUIDE = ROOT / "website" / "content" / "latest" / "guides" / "add-a-palette.md"


def loader(custom_dirs):
    return PaletteLoader(ROOT / "hueman" / "palettes", custom_dirs, logging.getLogger("hueman"))


def test_skeleton_loads_without_warnings(caplog):
    loader([SKELETON.parent]).load("skeleton")
    assert not caplog.records


def test_skeleton_has_only_the_required_content():
    data = yaml.safe_load(SKELETON.read_text(encoding="utf-8"))
    assert set(data) == {"meta", "base"}
    assert set(data["meta"]) == {"name"}
    assert set(data["base"]) == set(BASE_KEYS)
    for color in data["base"].values():
        assert re.fullmatch(r"#[0-9a-fA-F]{6}", color)


def test_skeleton_is_not_a_packaged_palette():
    assert "skeleton" not in loader([]).list_palettes()


def test_guide_copy_matches_the_skeleton_file():
    blocks = re.findall(r"^```yaml\n(.*?)^```$", GUIDE.read_text(encoding="utf-8"), re.M | re.S)
    assert SKELETON.read_text(encoding="utf-8") in blocks
