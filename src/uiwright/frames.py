"""The frame around a screen: a desktop window, a browser bar or a phone (APP-02, ADR-0006)."""

import re
from html import escape
from importlib.resources import files

from uiwright.apps import SAFE_BOTTOM, SAFE_TOP, SIZES, AppType


def frame_css(app_type: AppType | None) -> str:
    """The frame's styles; empty for a project with no app type."""
    if app_type is None:
        return ""
    css = files("uiwright").joinpath("assets", "frame.css").read_text(encoding="utf-8")
    size = SIZES[app_type][0]
    values = f"--uiw-frame-width: {size.width}px; --uiw-frame-height: {size.height}px;"
    if app_type is AppType.MOBILE:
        values += f" --uiw-safe-top: {SAFE_TOP}px; --uiw-safe-bottom: {SAFE_BOTTOM}px;"
    return f".uiw-app--{app_type} {{ {values} }}\n{css}"


def _host(name: str) -> str:
    """A made-up address for the browser bar; .example never resolves (RFC 2606)."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "app"
    return f"{slug}.example"


def frame_html(app_type: AppType | None, name: str, screen_id: str, title: str, body: str) -> str:
    """The screen's markup inside its frame. The frame parts are aria-hidden decoration."""
    if app_type is None:
        return body
    view = f'<div class="uiw-app-view">\n{body.strip()}\n</div>'
    if app_type is AppType.DESKTOP:
        shown = f"{name} \N{EN DASH} {title}" if name else title
        before = (
            '<div class="uiw-window-bar" aria-hidden="true">'
            '<span class="uiw-window-title">' + escape(shown) + "</span>"
            '<span class="uiw-window-buttons"><i class="uiw-window-min"></i>'
            '<i class="uiw-window-max"></i><i class="uiw-window-close"></i></span></div>'
        )
        after = ""
    elif app_type is AppType.WEB:
        before = (
            '<div class="uiw-browser-bar" aria-hidden="true"><span class="uiw-browser-dots">'
            "<i></i><i></i><i></i></span>"
            f'<span class="uiw-browser-address">{escape(_host(name))}/{escape(screen_id)}</span>'
            "</div>"
        )
        after = ""
    else:
        before = (
            '<div class="uiw-phone-status" aria-hidden="true"><span>10:24</span>'
            '<span class="uiw-phone-signs"><i class="uiw-phone-signal"></i>'
            '<i class="uiw-phone-battery"></i></span></div>'
        )
        after = '<div class="uiw-phone-home" aria-hidden="true"><i></i></div>'
    return f'<div class="uiw-app uiw-app--{app_type}">\n{before}\n{view}\n{after}</div>'
