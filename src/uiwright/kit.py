"""The component kit: kit.yaml, one Jinja macro file per component, and the sandboxed renderer."""

import traceback
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from jinja2 import FileSystemLoader, StrictUndefined, TemplateError, TemplateSyntaxError
from jinja2.exceptions import SecurityError
from jinja2.sandbox import ImmutableSandboxedEnvironment
from pydantic import BaseModel, ConfigDict, Field

from uiwright.apps import AppType
from uiwright.errors import RefusedError
from uiwright.project import UiProject, load_yaml

KIT_COMPONENTS = (
    "button",
    "field",
    "select",
    "checkbox",
    "table",
    "card",
    "tabs",
    "nav_rail",
    "dialog",
    "toast",
    "badge",
    "empty_state",
)

# Components made for one app type (ADR-0006). The twelve above are the shared starter kit.
APP_COMPONENTS = {
    AppType.DESKTOP: ("menu_bar", "toolbar", "data_grid", "status_bar"),
    AppType.WEB: ("site_header", "breadcrumbs", "steps", "pagination"),
    AppType.MOBILE: ("nav_bar", "tab_bar", "list", "sheet"),
}


class KitComponent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    usage: str
    params: str
    example: str
    apps: list[AppType] = Field(default_factory=list, description="Empty means every app type.")


class KitFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    components: list[KitComponent]


@dataclass(frozen=True)
class Kit:
    components: list[KitComponent]
    css: str

    @property
    def names(self) -> list[str]:
        return [c.name for c in self.components]

    def component(self, name: str) -> KitComponent:
        for component in self.components:
            if component.name == name:
                return component
        raise RefusedError(f"the kit has no component named {name!r}")

    def example(self, name: str) -> str:
        return self.component(name).example

    def suits(self, name: str, app_type: AppType | None) -> bool:
        """Whether a screen of this app type may use the component. No type allows them all."""
        apps = self.component(name).apps
        return app_type is None or not apps or app_type in apps

    def shown_for(self, app_types: set[AppType | None]) -> list[KitComponent]:
        """The components worth showing beside screens of these types, in kit order.

        A screen with no type gets the shared parts, not the ones made for a single type.
        """
        return [
            c
            for c in self.components
            if any(a in c.apps for a in app_types)
            or not c.apps
            or (None in app_types and len(c.apps) > 1)
        ]


def load_kit(project: UiProject) -> Kit:
    """Read ui/kit/kit.yaml and check every listed component has its macro file."""
    project.require_ui()
    kit_file = project.kit_dir / "kit.yaml"
    if not kit_file.is_file():
        raise RefusedError(f"{project.rel(kit_file)} is missing; run uiw init in a new folder")
    parsed = load_yaml(kit_file, KitFile, root=project.root)
    for component in parsed.components:
        macro = project.kit_dir / f"{component.name}.html"
        if not macro.is_file():
            raise RefusedError(
                f"kit.yaml lists {component.name} but {project.rel(macro)} is missing"
            )
    css_file = project.kit_dir / "kit.css"
    css = css_file.read_text(encoding="utf-8") if css_file.is_file() else ""
    return Kit(components=parsed.components, css=css)


def make_env(project: UiProject, kit: Kit) -> ImmutableSandboxedEnvironment:
    """A sandboxed, autoescaping, strict environment with every kit macro under ``kit``."""
    env = ImmutableSandboxedEnvironment(
        loader=FileSystemLoader(project.ui),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=False,
        lstrip_blocks=False,
    )
    macros: dict[str, Any] = {}
    for name in kit.names:
        module = _guard(project, lambda n=name: env.get_template(f"kit/{n}.html").module)
        macros[name] = getattr(module, name, None)
        if macros[name] is None:
            raise RefusedError(f"ui/kit/{name}.html does not define a macro named {name}")
    env.globals["kit"] = SimpleNamespace(**macros)
    return env


def _where(project: UiProject, error: BaseException) -> str:
    """file:line of the innermost template frame, relative to the project root."""
    if isinstance(error, TemplateSyntaxError) and error.filename:
        return f"{_rel(project, error.filename)}:{error.lineno}"
    for frame in reversed(traceback.extract_tb(error.__traceback__)):
        if frame.filename.endswith(".html"):
            return f"{_rel(project, frame.filename)}:{frame.lineno}"
    return "template"


def _rel(project: UiProject, filename: str) -> str:
    path = Path(filename)
    try:
        return path.resolve().relative_to(project.root.resolve()).as_posix()
    except ValueError:
        return path.name


def _guard(project: UiProject, fn: Any) -> Any:
    """Run a render and turn template failures into refusals that name file and line."""
    try:
        return fn()
    except SecurityError as error:
        raise RefusedError(f"{_where(project, error)}: not allowed in screens: {error}") from error
    except TemplateError as error:
        raise RefusedError(f"{_where(project, error)}: {error.message or error}") from error


def render_template(
    project: UiProject, env: ImmutableSandboxedEnvironment, name: str, context: dict[str, Any]
) -> str:
    return str(_guard(project, lambda: env.get_template(name).render(**context)))


def render_source(project: UiProject, env: ImmutableSandboxedEnvironment, source: str) -> str:
    return str(_guard(project, lambda: env.from_string(source).render()))


def render_snippet(project: UiProject, source: str) -> str:
    """Render a template string with the kit; used for kit examples and tests."""
    kit = load_kit(project)
    return render_source(project, make_env(project, kit), source)
