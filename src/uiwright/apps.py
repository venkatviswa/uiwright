"""App types: desktop, web or mobile, set in ui/app.yaml and overridden per screen (APP-01)."""

from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from uiwright.project import UiProject, load_yaml


class AppType(StrEnum):
    DESKTOP = "desktop"
    WEB = "web"
    MOBILE = "mobile"


APP_LABELS = {
    AppType.DESKTOP: "Desktop app",
    AppType.WEB: "Web app",
    AppType.MOBILE: "Mobile app",
}


@dataclass(frozen=True)
class Size:
    """One size a screen is drawn at, in CSS pixels."""

    name: str
    width: int
    height: int


SIZES: dict[AppType, tuple[Size, ...]] = {
    AppType.DESKTOP: (Size("window", 1280, 800),),
    AppType.WEB: (Size("laptop", 1280, 800), Size("tablet", 820, 1100), Size("phone", 390, 844)),
    AppType.MOBILE: (Size("phone", 390, 844),),
}
# A project with no app type: a bare page at one of two widths, as before app types existed.
UNTYPED_SIZES = (Size("desktop", 1280, 800), Size("phone", 390, 844))

BREAKPOINTS = {"md": 768, "lg": 1024}  # web only; Tailwind's names and widths
SAFE_TOP, SAFE_BOTTOM = 47, 34  # phone status bar and home indicator
MIN_TAP_TARGET = 44


class AppConfig(BaseModel):
    """ui/app.yaml. A project without the file has no app type."""

    model_config = ConfigDict(extra="forbid")
    app_type: AppType | None = None
    name: str = ""


class _ScreenApp(BaseModel):
    """Only the app_type of a states.yaml; render.py validates the whole file."""

    app_type: AppType | None = None


def load_app(project: UiProject) -> AppConfig:
    if not project.app_file.is_file():
        return AppConfig()
    return load_yaml(project.app_file, AppConfig, root=project.root)


def screen_app(project: UiProject, screen_id: str) -> AppType | None:
    """The screen's own app_type if it sets one, else the project's."""
    path = project.require_screen(screen_id) / "states.yaml"
    own = load_yaml(path, _ScreenApp, root=project.root).app_type if path.is_file() else None
    return own or load_app(project).app_type


def sizes_for(app_type: AppType | None) -> tuple[Size, ...]:
    return SIZES[app_type] if app_type else UNTYPED_SIZES
