"""What each kit component becomes in the real app: PySide6, HTML or SwiftUI (HND-02)."""

from typing import Any

from uiwright.apps import BREAKPOINTS, MIN_TAP_TARGET, SAFE_BOTTOM, SAFE_TOP, SIZES, AppType

DESKTOP = {
    "button": "QPushButton (property variant = secondary or danger)",
    "field": "QLabel with a QLineEdit as its buddy",
    "select": "QLabel with a QComboBox as its buddy",
    "checkbox": "QCheckBox",
    "table": "QTableView on a QAbstractTableModel",
    "card": "QFrame (property role = card)",
    "tabs": "QTabWidget",
    "nav_rail": "QListWidget in a fixed-width left column",
    "dialog": "QDialog with a QDialogButtonBox",
    "toast": "a QFrame above the content with a QLabel and a close button",
    "badge": "QLabel (property role = badge)",
    "empty_state": "a centered QWidget with two QLabels and a QPushButton",
    "menu_bar": "QMenuBar with a QMenu per name, each command a QAction with a shortcut",
    "toolbar": "QToolBar sharing the menus' QActions",
    "data_grid": "QTableView on a QAbstractTableModel, a delegate for picked values and statuses",
    "status_bar": "QStatusBar, with a QProgressBar as a permanent widget",
}

WEB = {
    "button": "<button type> with the kit's classes",
    "field": "<label> tied to an <input>, aria-describedby for help and errors",
    "select": "<label> tied to a <select>",
    "checkbox": '<input type="checkbox"> tied to a <label>',
    "table": "<table> with <th scope> in a wrapper that scrolls sideways",
    "card": "<section> with a heading",
    "tabs": 'role="tablist" with arrow-key movement',
    "nav_rail": "<nav>, hidden below lg",
    "dialog": "<dialog> opened with showModal()",
    "toast": 'role="status", or role="alert" for errors',
    "badge": "<span>",
    "empty_state": "<div> with a heading and one <button>",
    "site_header": "<header> with a <nav>; below md the links move into a menu <button>",
    "breadcrumbs": '<nav aria-label="Breadcrumb"> around an <ol>',
    "steps": '<ol> with aria-current="step"',
    "pagination": '<nav aria-label="Pages"> with two <button>s',
}

MOBILE = {
    "button": "Button with .buttonStyle(.borderedProminent) or .bordered, .controlSize(.large)",
    "field": "TextField in a Form, with LabeledContent for its label",
    "select": "Picker with .pickerStyle(.menu)",
    "checkbox": "Toggle",
    "card": "GroupBox",
    "tabs": "Picker with .pickerStyle(.segmented)",
    "dialog": ".alert or .confirmationDialog",
    "toast": "an overlay at the top edge, announced with AccessibilityNotification",
    "badge": "Text in a Capsule, or .badge on a row",
    "empty_state": "ContentUnavailableView",
    "nav_bar": "NavigationStack with .navigationTitle and .toolbar",
    "tab_bar": "TabView with a Tab per place",
    "list": "List with Section; rows that open are NavigationLink",
    "sheet": ".sheet with .presentationDetents([.medium])",
}

BUILD_WITH = {AppType.DESKTOP: DESKTOP, AppType.WEB: WEB, AppType.MOBILE: MOBILE}

BUILD: dict[AppType, dict[str, str]] = {
    AppType.DESKTOP: {
        "qt": "PySide6 widgets, styled by ui/build/theme-light.qss, ui/build/theme-dark.qss "
        "and ui/build/tokens.py"
    },
    AppType.WEB: {
        "web": "HTML and Tailwind: ui/build/tokens.css with ui/build/tailwind.theme.js "
        "(or ui/build/utilities.css) and the kit macros in ui/kit/"
    },
    AppType.MOBILE: {
        "swiftui": "SwiftUI views; make one color set per name in tokens.color_values, "
        "with its light and dark value"
    },
}

_WINDOW, _PHONE = SIZES[AppType.DESKTOP][0], SIZES[AppType.MOBILE][0]
_WIDTHS = [str(size.width) for size in SIZES[AppType.WEB]]

ACCEPTANCE: dict[AppType, list[str]] = {
    AppType.DESKTOP: [
        f"The window opens at {_WINDOW.width} by {_WINDOW.height}; extra room goes to the main "
        "content, not the bars.",
        "Every toolbar command is also in a menu, with a keyboard shortcut.",
        "Tab moves through the controls in reading order.",
    ],
    AppType.WEB: [
        f"The page matches at {', '.join(_WIDTHS[:-1])} and {_WIDTHS[-1]} wide, with no sideways "
        "scrolling of the page.",
        f"Layout changes at {BREAKPOINTS['md']} (md) and {BREAKPOINTS['lg']} (lg).",
    ],
    AppType.MOBILE: [
        f"The screen matches at {_PHONE.width} by {_PHONE.height}, inside the safe areas "
        f"({SAFE_TOP} above and {SAFE_BOTTOM} below in the mockup).",
        f"Everything a person taps is at least {MIN_TAP_TARGET} by {MIN_TAP_TARGET} points.",
        "Text uses the system text styles, so it follows the person's text size.",
    ],
}


def build_with(app_type: AppType, component: str) -> str:
    """What to build a component with; a project's own component points at its markup."""
    return BUILD_WITH[app_type].get(component, "its rendered markup: this project's own component")


def sizes_data(app_type: AppType) -> list[dict[str, Any]]:
    return [{"name": s.name, "width": s.width, "height": s.height} for s in SIZES[app_type]]
