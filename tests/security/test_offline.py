"""Nothing in the package talks to the network (THR-01)."""

import re

from tests.conftest import REPO

SRC = REPO / "src" / "figma_lite"
NETWORK = re.compile(
    r"^\s*(?:import|from)\s+(?:requests|httpx|urllib\.request|http\.client|aiohttp|socket)\b",
    re.MULTILINE,
)


def test_no_network_client_imports() -> None:
    offenders = [p.name for p in SRC.rglob("*.py") if NETWORK.search(p.read_text("utf-8"))]
    assert offenders == []


def test_server_binds_loopback_only() -> None:
    server = (SRC / "server.py").read_text("utf-8")
    assert '"127.0.0.1"' in server
    assert "0.0.0.0" not in server  # noqa: S104 - asserting it is absent


def test_board_template_has_no_external_urls() -> None:
    board = (SRC / "assets" / "board.html").read_text("utf-8")
    assert not re.search(r"""(?:src|href)\s*=\s*["'](?:https?:)?//""", board)
    assert "@import" not in board
