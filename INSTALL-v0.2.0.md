# Pike Labs Design Guide MCP — v0.2.0 update

Copy the four Python files into the project root, alongside `design.py` and `server.py`. Do not replace your existing JSON, server, workflow, or deployment configuration.

1. Add `tinycss2==1.5.1` to `requirements.txt` (retain `mcp==2.3.0`). Install in your existing virtual environment: `python -m pip install -r requirements.txt`.
2. Add `from advanced_tools import register_tools` near the other imports in `server.py`. Add `register_tools(mcp)` at module level, after your existing ten tool definitions and BEFORE `if __name__ == "__main__":`. Optionally bump the MCPServer version to `0.2.0`.
3. Add `COPY generators.py validators.py advanced_tools.py ./` to the Dockerfile alongside the existing Python COPY lines, before `USER appuser`. Keep existing configuration intact.
4. Run `python -m unittest -v test_advanced_tools` and `python -m py_compile design.py server.py generators.py validators.py advanced_tools.py`.
5. Run the server and use Inspector to verify 19 tools. Then commit and push, check the GitHub Actions build and redeploy the latest image in TrueNAS. Verify all 19 tools over the existing network endpoint.

## Optional existing bug fix

The original JSON stores base/text colors as objects with `hex` fields, unlike accents which are strings. If `design.get_color()` still returns `colors[color_name]` directly, change that return to:

```python
value = colors[color_name]
return value['hex'] if isinstance(value, dict) else value
```

## Tool inputs

- `generate_css`: `{"include_components": true}` (false for tokens only)
- `generate_python_theme`, `generate_esphome_colors`, `generate_ha_theme`: `{}`
- `get_component_pattern`: `{"component_name": "primary button"}`
- `get_platform_rules`: `{"platform": "Wiki.js"}`
- `validate_colors`: `{"code": "color = '#ff0000'", "language": "generic"}` (use `css` for stylesheets)
- `validate_css`: `{"css": ".button { background: #cba6f7; color: white; }"}`
- `check_contrast`: `{"foreground": "crust", "background": "mauve"}`

## Scope and testing

Generators use the existing JSON for palette, semantic roles, token values, and lookups. The general CSS component template implements v1.0 design patterns; update it if those patterns change. It does not generate Wiki.js-specific styles or bundle fonts. Home Assistant output is a dark starter theme using classic variables, not the full Catppuccin community port. New frontend components and custom cards can require additional overrides. ESPHome output is a color section to merge, not a full device configuration.

Validators are static checks, not full CSS grammar, browser or accessibility audits. Generic scanning can match comments or non-color hexadecimal values; named colors are recognized in CSS mode. Unresolved variables, opacity, and unsupported color spaces require review. The suggested nearest palette color is a numerical RGB match, not necessarily the right semantic choice. `passed` means no detected violations; inspect `status` and `warnings` before accepting a result. Contrast inputs are opaque palette names or hexadecimal RGB values; AA/AAA thresholds are evaluated before rounding.

Local testing: 11 unit tests passed against the original JSON with a compatible design.py getter module. Python output parsed; both generated YAML outputs parsed; actual MCP SDK registration/network startup and deployment still need verification on your machine. No existing files or remote repository were modified.
