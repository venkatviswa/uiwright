"""fl init (CLI-02)."""

from pathlib import Path

import pytest

from figma_lite.errors import RefusedError
from figma_lite.init import init_project


def test_init_writes_the_starter_tree(workdir: Path) -> None:
    result = init_project(workdir)
    for rel in (
        "ui/tokens/tokens.json",
        "ui/tokens/themes/light.json",
        "ui/tokens/themes/dark.json",
        "ui/flows/flows.yaml",
    ):
        assert (workdir / rel).is_file(), rel
    assert (workdir / "ui/screens").is_dir()
    assert (workdir / "ui/comments").is_dir()
    assert "ui/tokens/tokens.json" in result.written


def test_init_refuses_over_existing_file_and_writes_nothing(workdir: Path) -> None:
    (workdir / "ui/tokens").mkdir(parents=True)
    (workdir / "ui/tokens/tokens.json").write_text("{}", encoding="utf-8")
    with pytest.raises(RefusedError, match=r"ui/tokens/tokens\.json"):
        init_project(workdir)
    assert not (workdir / "ui/flows").exists()
    assert (workdir / "ui/tokens/tokens.json").read_text(encoding="utf-8") == "{}"
