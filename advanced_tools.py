"""Register the nine v0.2.0 tools on the existing MCP server."""
import generators
import validators


def register_tools(mcp) -> None:
    # Functions are defined inside this registration function so they attach
    # to the existing MCPServer instance rather than creating a second one.
    # Type hints and docstrings become the tool schemas and descriptions.
    @mcp.tool()
    def generate_css(include_components: bool = True) -> str:
        """Generate general web CSS using Pike Labs Mocha tokens and optional component styles. Not for Wiki.js or official platform themes."""
        return generators.generate_css(include_components)

    @mcp.tool()
    def generate_python_theme() -> str:
        """Generate an importable Python module with color, semantic role, font and pixel-size dictionaries."""
        return generators.generate_python_theme()

    @mcp.tool()
    def generate_esphome_colors() -> str:
        """Generate the ESPHome YAML color section with all canonical IDs, including ctp_text and ctp_base. Merge into existing color section."""
        return generators.generate_esphome_colors()

    @mcp.tool()
    def generate_ha_theme() -> str:
        """Generate a standalone Home Assistant Mocha starter theme. Prefer the community Catppuccin theme when available; test card-specific behavior."""
        return generators.generate_ha_theme()

    @mcp.tool()
    def get_component_pattern(component_name: str) -> dict:
        """Retrieve one component pattern, e.g. primary button, status badge, data card, tables or code block. Returns available keys if unknown."""
        return generators.get_component_pattern(component_name)

    @mcp.tool()
    def get_platform_rules(platform: str) -> dict:
        """Retrieve specific platform rules: Home Assistant, Mushroom, ESPHome, CYD, Flask, Wiki.js or Catppuccin. Returns available keys if unknown."""
        return generators.get_platform_rules(platform)

    @mcp.tool()
    def validate_colors(code: str, language: str = 'generic') -> dict:
        """Check explicit colors against the Mocha palette. Use language='css' for CSS-aware parsing; generic is a literal scan. Returns line numbers and nearest palette suggestions."""
        return validators.validate_colors(code, language)

    @mcp.tool()
    def validate_css(css: str) -> dict:
        """Statically inspect CSS for off-palette colors, changed canonical tokens, shadows, accent-fill text and direct contrast problems. Review warnings; not a browser audit."""
        return validators.validate_css(css)

    @mcp.tool()
    def check_contrast(foreground: str, background: str) -> dict:
        """Calculate WCAG AA and AAA contrast for two opaque colors. Accepts palette names or opaque #RGB/#RRGGBB hexadecimal colors, e.g. crust and mauve."""
        return validators.check_contrast(foreground, background)
