# Screen format

```
ui/screens/import-file/
  notes.md      # heading, purpose paragraph, "Intent: INT-012"
  states.yaml   # title + states with their data
  screen.html   # Jinja template using kit.* macros
```

`states.yaml`:

```yaml
title: Choose a file
states:
  empty: {}
  error:
    error: Row 1 has 3 empty column names.
  full:
    file: accounts-2026-12.csv
    rows:
      - {Name: Northwind Trading, City: Leesburg}
```

A screen whose app type differs from the project's adds `app_type: desktop`, `web` or `mobile` next to `title`.

`screen.html` (the template sees each state's data plus `state` and `screen`):

```html
<main class="p-8 flex flex-col gap-6">
  <h1 class="text-2xl font-semibold">Choose a file</h1>
  {% if state == "empty" %}
    {{ kit.empty_state("No file yet", body="Choose a CSV.", action={"label": "Choose file", "id": "choose-file"}) }}
  {% elif state == "error" %}
    {{ kit.field("File", "file", error=error, id="file-field") }}
  {% else %}
    {{ kit.table(["Name", "City"], rows, id="preview") }}
    {{ kit.button("Next: map fields", id="next-map") }}
  {% endif %}
</main>
```

Components with a body use `{% call kit.card("Title") %}...{% endcall %}`. The full list, parameters and an example of each are in `ui/kit/kit.yaml`.
