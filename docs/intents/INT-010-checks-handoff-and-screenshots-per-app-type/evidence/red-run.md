# INT-010 red run

Command: `uv run --locked pytest -q tests/unit/test_app_rules.py tests/unit/test_handoff.py tests/unit/test_screenshot.py` before the change (December 21, 2026).

```text
22 failed, 9 passed in 3.64s
E       KeyError: 'app_type'
FAILED tests/unit/test_app_rules.py::test_a_rule_after_a_css_comment_is_read
FAILED tests/unit/test_app_rules.py::test_breakpoint_classes_are_for_web_screens[desktop]
FAILED tests/unit/test_app_rules.py::test_breakpoint_classes_are_for_web_screens[mobile]
FAILED tests/unit/test_app_rules.py::test_breakpoint_classes_pass_on_web_and_still_follow_the_scale
FAILED tests/unit/test_app_rules.py::test_component_made_for_another_app_type_fails[desktop-kit.nav_bar("A")-kit.menu_bar]
FAILED tests/unit/test_app_rules.py::test_component_made_for_another_app_type_fails[mobile-kit.table(["A"], [])-kit.list]
FAILED tests/unit/test_app_rules.py::test_component_made_for_another_app_type_fails[web-kit.tab_bar([{"label": "A"}, {"label": "B"}])-kit.site_header]
FAILED tests/unit/test_app_rules.py::test_desktop_window_has_a_menu_bar - Ass...
FAILED tests/unit/test_app_rules.py::test_every_kit_example_passes_on_its_own_app_types[web]
FAILED tests/unit/test_app_rules.py::test_fixed_parts_would_leave_the_safe_area
FAILED tests/unit/test_app_rules.py::test_small_tap_targets_fail[<a href="#" class="text-accent-fg">More</a>-no height]
FAILED tests/unit/test_app_rules.py::test_small_tap_targets_fail[{{ kit.button("Go", size="sm", id="go") }}-28]
FAILED tests/unit/test_app_rules.py::test_tab_bar_holds_two_to_five_places - ...
FAILED tests/unit/test_app_rules.py::test_web_columns_start_as_one_on_a_phone
FAILED tests/unit/test_app_rules.py::test_web_nav_rail_is_hidden_on_a_phone
FAILED tests/unit/test_app_rules.py::test_web_page_has_one_heading - Assertio...
FAILED tests/unit/test_handoff.py::test_handoff_names_what_to_build_with[desktop-QTableView-qt-1280 by 800]
FAILED tests/unit/test_handoff.py::test_handoff_names_what_to_build_with[mobile-List-swiftui-44]
FAILED tests/unit/test_handoff.py::test_handoff_names_what_to_build_with[web-input-web-1280, 820 and 390]
FAILED tests/unit/test_handoff.py::test_handoff_without_an_app_type_is_as_before
FAILED tests/unit/test_screenshot.py::test_a_mobile_screen_is_taken_at_its_own_size
FAILED tests/unit/test_screenshot.py::test_a_web_screen_is_taken_at_every_breakpoint
```

The nine that pass are the older handoff and screenshot tests, the two kit galleries with no breakpoint class, and the two cases where nothing should be reported.
