"""Test isolation: no network, a temporary HOME and data dir, no colour."""

import socket
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent


class NetworkBlockedError(RuntimeError):
    """Raised when a test tries to open a network connection."""


LOOPBACK = {"127.0.0.1", "localhost", "::1"}


@pytest.fixture(autouse=True)
def _no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Refuse every connection except to this machine's loopback (fl serve tests use it)."""
    real_connect = socket.socket.connect
    real_create = socket.create_connection

    def connect(self: socket.socket, address: object) -> None:
        if isinstance(address, tuple) and address and address[0] in LOOPBACK:
            real_connect(self, address)
            return
        raise NetworkBlockedError("tests must not open network connections")

    def create_connection(address: tuple[str, int], *args: object, **kwargs: object) -> object:
        if address[0] in LOOPBACK:
            return real_create(address, *args, **kwargs)  # type: ignore[arg-type]
        raise NetworkBlockedError("tests must not open network connections")

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket, "create_connection", create_connection)


@pytest.fixture(autouse=True)
def _isolated_env(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("FIGMA_LITE_DATA_DIR", str(tmp_path_factory.mktemp("data")))
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A clean working directory, set as the current directory."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def started(workdir: Path) -> Path:
    """A project with the starter ui/ folder written by fl init."""
    from figma_lite.init import init_project

    init_project(workdir)
    return workdir


def write_screen(root: Path, screen_id: str, template: str, states: str) -> Path:
    """Write a screen folder for tests: screen.html, states.yaml and notes.md."""
    folder = root / "ui" / "screens" / screen_id
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "screen.html").write_text(template, encoding="utf-8")
    (folder / "states.yaml").write_text(states, encoding="utf-8")
    (folder / "notes.md").write_text(f"# {screen_id}\n\nTest screen.\n", encoding="utf-8")
    return folder
