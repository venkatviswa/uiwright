"""The skill zip and the example in the skill's own reference (SKL-01)."""

import re
import zipfile
from pathlib import Path

from typer.testing import CliRunner

from tests.conftest import REPO
from tests.scripts_loader import load_script
from uiwright.cli import app

skill_zip = load_script("build_skill_zip")


def test_zip_has_one_folder_with_skill_md(tmp_path: Path) -> None:
    out = tmp_path / "uiwright-skill.zip"
    names = skill_zip.build(out)
    assert "uiwright/SKILL.md" in names
    assert all(name.startswith("uiwright/") for name in names)
    with zipfile.ZipFile(out) as archive:
        text = archive.read("uiwright/SKILL.md").decode("utf-8")
    front = re.match(r"---\nname: uiwright\ndescription: (.+)\n---\n", text)
    assert front is not None
    assert len(front.group(1)) < 1024
    first = out.read_bytes()
    skill_zip.build(out)
    assert out.read_bytes() == first


def test_reference_example_passes_fl_check(started: Path) -> None:
    reference = (REPO / "skill/uiwright/references/screen-format.md").read_text("utf-8")
    blocks = re.findall(r"```(\w+)\n(.*?)```", reference, re.DOTALL)
    states = next(body for lang, body in blocks if lang == "yaml")
    template = next(body for lang, body in blocks if lang == "html")
    folder = started / "ui/screens/import-file"
    folder.mkdir(parents=True)
    (folder / "states.yaml").write_text(states, encoding="utf-8")
    (folder / "screen.html").write_text(template, encoding="utf-8")
    (folder / "notes.md").write_text("# Choose a file\n\nPick the CSV.\n", encoding="utf-8")
    result = CliRunner().invoke(app, ["check", "--root", str(started)])
    assert result.exit_code == 0, result.output
