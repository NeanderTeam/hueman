"""Tests for scripts/freeze-docs.sh (release docs freeze + skill version bump)."""

import shutil
import subprocess
from pathlib import Path

import pytest

if shutil.which("bash") is None or shutil.which("python3") is None:
    pytest.skip("bash and python3 are required", allow_module_level=True)

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "freeze-docs.sh"

SKILL = """---
name: hueman
description: "Operate hueman, a Python CLI."
license: MIT
metadata:
  version: "0.2.0"
  compatible-with:
    hueman: ">=0.2.0"
---

# hueman

Body line mentioning 0.2.0 stays untouched.
"""

VERSIONS = (
    '{"default": "latest", "versions": '
    '[{"id": "latest", "channel": "latest", "updated": "2000-01-01"}]}\n'
)


def make_repo(tmp_path, with_root_skill=True):
    (tmp_path / "scripts").mkdir()
    shutil.copy(SCRIPT, tmp_path / "scripts" / "freeze-docs.sh")
    content = tmp_path / "website" / "content" / "latest"
    content.mkdir(parents=True)
    (content / "page.md").write_text("page\n", encoding="utf-8")
    data = tmp_path / "website" / "data"
    data.mkdir(parents=True)
    (data / "versions.json").write_text(VERSIONS, encoding="utf-8")
    site_skill = tmp_path / "website" / "skills" / "latest" / "hueman"
    site_skill.mkdir(parents=True)
    (site_skill / "SKILL.md").write_text(SKILL, encoding="utf-8")
    if with_root_skill:
        root_skill = tmp_path / "skills" / "hueman"
        root_skill.mkdir(parents=True)
        (root_skill / "SKILL.md").write_text(SKILL, encoding="utf-8")
    return tmp_path


def run(root, tag):
    return subprocess.run(
        ["bash", str(root / "scripts" / "freeze-docs.sh"), tag],
        cwd=root,
        capture_output=True,
        text=True,
    )


def test_freeze_bumps_skill_version_in_all_copies(tmp_path):
    root = make_repo(tmp_path)
    result = run(root, "v9.9.9")
    assert result.returncode == 0, result.stderr
    expected = SKILL.replace('version: "0.2.0"', 'version: "9.9.9"').replace(
        'hueman: ">=0.2.0"', 'hueman: ">=9.9.9"'
    )
    for rel in (
        "skills/hueman/SKILL.md",
        "website/skills/latest/hueman/SKILL.md",
        "website/skills/v9.9.9/hueman/SKILL.md",
    ):
        assert (root / rel).read_text(encoding="utf-8") == expected, rel


def test_freeze_without_root_skill_still_snapshots(tmp_path):
    root = make_repo(tmp_path, with_root_skill=False)
    result = run(root, "v9.9.9")
    assert result.returncode == 0, result.stderr
    assert not (root / "skills").exists()
    snap = root / "website" / "skills" / "v9.9.9" / "hueman" / "SKILL.md"
    assert 'version: "9.9.9"' in snap.read_text(encoding="utf-8")


def test_freeze_rejects_tag_without_v_prefix(tmp_path):
    root = make_repo(tmp_path)
    result = run(root, "9.9.9")
    assert result.returncode == 2
    assert 'version: "0.2.0"' in (
        root / "skills" / "hueman" / "SKILL.md"
    ).read_text(encoding="utf-8")


def snapshot_tree(root):
    return {
        str(p.relative_to(root)): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_freeze_refuses_existing_skills_dst_without_mutation(tmp_path):
    root = make_repo(tmp_path)
    (root / "website" / "skills" / "v9.9.9").mkdir()
    before = snapshot_tree(root)
    result = run(root, "v9.9.9")
    assert result.returncode == 1
    assert "refusing to overwrite existing skills freeze" in result.stderr
    assert snapshot_tree(root) == before
    assert not (root / "website" / "content" / "v9.9.9").exists()


def test_freeze_duplicate_versions_entry_leaves_skill_files_untouched(tmp_path):
    root = make_repo(tmp_path)
    versions = root / "website" / "data" / "versions.json"
    versions.write_text(
        '{"versions": [{"id": "latest", "channel": "latest"},'
        ' {"id": "v9.9.9", "channel": "release"}]}\n',
        encoding="utf-8",
    )
    before = snapshot_tree(root)
    result = run(root, "v9.9.9")
    assert result.returncode != 0
    assert "already has entry" in result.stderr
    assert snapshot_tree(root) == before
    assert not (root / "website" / "content" / "v9.9.9").exists()
    assert not (root / "website" / "skills" / "v9.9.9").exists()


@pytest.mark.parametrize(
    "bad",
    [
        SKILL.replace('version: "0.2.0"', "version: 0.2.0"),
        SKILL.replace('  version: "0.2.0"', '    version: "0.2.0"'),
        SKILL.replace('    hueman: ">=0.2.0"', '  hueman: ">=0.2.0"'),
    ],
    ids=["unquoted-version", "wrong-version-indent", "wrong-hueman-indent"],
)
def test_freeze_fails_when_frontmatter_does_not_match(tmp_path, bad):
    root = make_repo(tmp_path)
    skill = root / "skills" / "hueman" / "SKILL.md"
    skill.write_text(bad, encoding="utf-8")
    before = snapshot_tree(root)
    result = run(root, "v9.9.9")
    assert result.returncode != 0
    assert "skills/hueman/SKILL.md" in result.stderr
    assert snapshot_tree(root) == before


def test_freeze_only_edits_frontmatter_lines(tmp_path):
    root = make_repo(tmp_path)
    body = SKILL + '\n```yaml\n    version: "0.2.0"\nversion: "0.2.0"\n      hueman: ">=0.2.0"\n```\n'
    for rel in ("skills/hueman/SKILL.md", "website/skills/latest/hueman/SKILL.md"):
        (root / rel).write_text(body, encoding="utf-8")
    result = run(root, "v9.9.9")
    assert result.returncode == 0, result.stderr
    out = (root / "skills" / "hueman" / "SKILL.md").read_text(encoding="utf-8")
    assert '  version: "9.9.9"' in out and '    hueman: ">=9.9.9"' in out
    tail = out.split("```yaml", 1)[1]
    assert '    version: "0.2.0"\nversion: "0.2.0"\n      hueman: ">=0.2.0"' in tail
