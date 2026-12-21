# INT-011 red run

Command: `uv run --locked pytest -q tests/unit/test_board.py tests/unit/test_board_script.py tests/integration/test_app_types_example.py` before the change (December 21, 2026).

```text
9 failed, 4 passed in 2.00s
E         ReferenceError: count is not defined
E       FileNotFoundError: [Errno 2] No such file or directory: 'examples/import-app-types/ui'
E       KeyError: 'app_type'
FAILED tests/unit/test_board.py::test_board_draws_each_screen_in_the_frame_of_its_app_type
FAILED tests/unit/test_board.py::test_board_is_named_after_the_app - Assertio...
FAILED tests/unit/test_board_script.py::test_board_draws_a_screen_that_has_an_open_comment
FAILED tests/unit/test_board_script.py::test_a_project_with_no_app_type_keeps_its_board
FAILED tests/unit/test_board_script.py::test_screens_are_grouped_by_app_type_and_web_is_drawn_at_three_sizes
FAILED tests/unit/test_board_script.py::test_everything_fits_across_a_phone
FAILED tests/integration/test_app_types_example.py::test_the_same_two_screens_are_drawn_for_each_app_type
FAILED tests/integration/test_app_types_example.py::test_the_example_passes_check_and_builds
FAILED tests/integration/test_app_types_example.py::test_there_is_one_flow_for_each_app_type
```
