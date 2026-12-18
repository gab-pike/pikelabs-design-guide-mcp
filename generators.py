"""Generate deterministic Pike Labs code from the existing JSON specification."""
from pprint import pformat
import re
import design


# Both the existing getters and this module use the same JSON document.
# Base layers/text are dictionaries with a hex field; accents are strings.
def palette() -> dict[str, str]:
    """Flatten the three palette groups into name -> hexadecimal color."""
    source = design.get_palette()
    return {
        name: (value['hex'] if isinstance(value, dict) else value).lower()
        for group in ('base_layers', 'text_and_overlays', 'accents')
        for name, value in source[group].items()
    }


def semantic_colors() -> dict[str, str]:
    """Resolve each semantic role through its named palette color."""
    colors = palette()
    return {name: colors[entry['color']]
            for name, entry in design.get_semantic_colors()['roles'].items()}


def _slug(value: str) -> str:
    """Make human-readable names comparable to JSON keys."""
    return re.sub(r'[^a-z0-9]+', '', value.casefold())


def _lookup(query: str, entries: dict, aliases: dict, label: str) -> dict:
    # Exact normalized names first, then documented aliases. No guessing.
    keys = {_slug(key): key for key in entries}
    key = keys.get(_slug(query)) or aliases.get(_slug(query))
    if key not in entries:
        return {'found': False, 'query': query, 'available': list(entries)}
    return {'found': True, label: key, 'specification': entries[key]}


def get_component_pattern(component_name: str) -> dict:
    """Look up a single component; return available keys on a miss."""
    return _lookup(component_name, design.get_component_patterns(), {
        'button': 'primary_button', 'primary': 'primary_button',
        'secondary': 'secondary_button', 'destructive': 'destructive_button',
        'badge': 'status_badge', 'card': 'data_card', 'table': 'tables',
        'callout': 'callout_note', 'note': 'callout_note',
    }, 'component')


def get_platform_rules(platform: str) -> dict:
    """Retrieve platform-specific rules, including intentional exceptions."""
    entries = design.get_platform_guidance()
    aliases = {
        'ha': 'home_assistant_mushroom', 'homeassistant': 'home_assistant_mushroom',
        'mushroom': 'home_assistant_mushroom', 'wiki': 'wiki_js',
        'flask': 'flask_apps_pocketbook_astrolog_future',
        'pocketbook': 'flask_apps_pocketbook_astrolog_future',
        'astrolog': 'flask_apps_pocketbook_astrolog_future',
        'esphome': 'esphome_cyd_displays', 'cyd': 'esphome_cyd_displays',
        'catppuccin': 'anything_with_an_official_catppuccin_port',
        'officialport': 'anything_with_an_official_catppuccin_port',
    }
    aliases.update({_slug(entry['platform']): key for key, entry in entries.items()})
    return _lookup(platform, entries, aliases, 'platform')


def generate_css(include_components: bool = True) -> str:
    """Return general web CSS, not a Wiki.js or Home Assistant theme."""
    # Preserve the canonical token names and values in the JSON.
    tokens = dict(design.get_css_properties()['tokens'])
    tokens.update({f'--{name}': entry['value']
                   for name, entry in design.get_spacing()['tokens'].items()})
    tokens.update({f'--role-{name.replace("_", "-")}': f'var(--{entry["color"]})'
                   for name, entry in design.get_semantic_colors()['roles'].items()})
    css = '/* Pike Labs / Catppuccin Mocha */\n:root {\n'
    css += '\n'.join(f'  {name}: {value};' for name, value in tokens.items())
    css += '\n  color-scheme: dark;\n}\n'
    if not include_components:
        return css

    # These selectors implement the component patterns in the JSON.
    # Font files are not bundled; load your chosen font faces separately.
    css += '''
body {
  background: var(--base);
  color: var(--text);
  font: 400 15px/1.65 var(--font-body);
}
h1, h2, h3, .button, .card-title { font-family: var(--font-display); }
h1 { color: var(--mauve); font-size: 40px; font-weight: 700; letter-spacing: -0.02em; }
h2 { color: var(--mauve); font-size: 26px; font-weight: 600; letter-spacing: -0.01em; }
h3 { color: var(--lavender); font-size: 17px; font-weight: 600; }
p { max-width: 68ch; color: var(--subtext1); }
a { color: var(--mauve); }
p a { color: var(--blue); }
.eyebrow { color: var(--peach); font: 500 11.5px var(--font-mono); text-transform: uppercase; letter-spacing: 0.14em; }
.button {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  font-weight: 600;
  cursor: pointer;
}
.button-primary { background: var(--mauve); color: var(--crust); }
.button-primary:hover { background: var(--lavender); color: var(--crust); }
.button-secondary { background: var(--surface0); color: var(--text); border-color: var(--surface1); }
.button-destructive { background: var(--red); color: var(--crust); }
.button:focus-visible, a:focus-visible { outline: 2px solid var(--mauve); outline-offset: 2px; }
.data-card {
  background: var(--surface0);
  border: 1px solid var(--surface1);
  border-radius: var(--radius-lg);
  padding: var(--space-3);
}
.data-value { font-family: var(--font-mono); font-size: 26px; color: var(--text); }
.data-caption { color: var(--overlay1); font-size: 13px; }
.status-badge { font: 400 11px var(--font-mono); border: 1px solid transparent; border-radius: 999px; padding: var(--space-1) var(--space-2); }
pre { background: var(--mantle); border: 1px solid var(--surface0); border-radius: var(--radius-md); padding: var(--space-3); overflow: auto; }
pre, code { font: 400 12.5px var(--font-mono); }
.syntax-keyword { color: var(--mauve); }
.syntax-string { color: var(--green); }
.syntax-value { color: var(--peach); }
.syntax-property { color: var(--sky); }
.syntax-comment { color: var(--overlay0); font-style: italic; }
.table-container { border-radius: var(--radius-md); overflow: auto; }
table { border-collapse: collapse; background: var(--mantle); width: 100%; }
th { background: var(--surface0); color: var(--lavender); font-family: var(--font-display); }
th, td { padding: var(--space-2); border-bottom: 1px solid var(--surface0); }
td { color: var(--subtext1); font-size: 13px; }
.callout-note { background: var(--mantle); border-left: 3px solid var(--peach); padding: var(--space-3); }
'''
    # Status badge opacity is explicitly allowed by the design specification.
    # RGBA values are computed from the palette instead of hard-coded.
    for role in ('success', 'warning', 'error', 'info'):
        hex_color = semantic_colors()[role]
        r, g, b = (int(hex_color[i:i+2], 16) for i in (1, 3, 5))
        css += (f'.status-{role} {{ color: var(--role-{role}); '
                f'background: rgba({r}, {g}, {b}, 0.15); '
                f'border-color: rgba({r}, {g}, {b}, 0.35); }}\n')
    return css


def generate_python_theme() -> str:
    """Return a standalone Python module, independent of GUI frameworks."""
    fonts = {name: item['family'] for name, item in design.get_typography()['fonts'].items()}
    sizes = {name: int(item['value'].removesuffix('px'))
             for name, item in design.get_spacing()['tokens'].items()}
    return ('"""Pike Labs theme constants; generated from the design specification."""\n\n'
            + '\n\n'.join(f'{name} = {pformat(value, sort_dicts=False)}' for name, value in (
                ('COLORS', palette()), ('SEMANTIC_COLORS', semantic_colors()),
                ('FONTS', fonts), ('SIZES_PX', sizes))) + '\n')


def generate_esphome_colors() -> str:
    """Return the ESPHome color section with canonical IDs and quoted hex."""
    # Existing IDs matter: text and base have ctp_ prefixes in the spec.
    entries = design.get_css_properties()['esphome']['color']
    return ('# Merge this section into your ESPHome configuration.\ncolor:\n' +
            ''.join(f'  - id: {item["id"]}\n    hex: "{item["hex"].upper()}"\n' for item in entries))


def generate_ha_theme() -> str:
    """Return a standalone starter theme, not a replacement for the official port."""
    c = palette()
    roles = semantic_colors()
    variables = {
        'primary-color': roles['primary'], 'accent-color': roles['secondary_accent'],
        'primary-background-color': c['base'], 'secondary-background-color': c['mantle'],
        'card-background-color': c['surface0'], 'ha-card-background': c['surface0'],
        'primary-text-color': c['text'], 'secondary-text-color': c['subtext1'],
        'text-primary-color': c['crust'], 'disabled-text-color': c['overlay0'],
        'divider-color': c['surface1'], 'sidebar-background-color': c['crust'],
        'sidebar-text-color': c['text'], 'sidebar-selected-text-color': c['mauve'],
        'sidebar-selected-icon-color': c['mauve'], 'app-header-background-color': c['mantle'],
        'app-header-text-color': c['text'], 'error-color': roles['error'],
        'warning-color': roles['warning'], 'success-color': roles['success'],
        'info-color': roles['info'], 'ha-card-border-color': c['surface1'],
        'ha-card-border-radius': design.get_spacing()['tokens']['radius-lg']['value'],
        'ha-card-border-width': '1px', 'ha-card-box-shadow': 'none',
        **{f'{name}-color': c[name] for name in ('red', 'green', 'yellow', 'blue', 'pink', 'purple') if name in c},
        'purple-color': c['mauve'], 'orange-color': c['peach'],
    }
    return ('# Starter theme. Prefer the community Catppuccin Mocha port where available.\n'
            '# Review card-specific behavior and contrast in Home Assistant.\n'
            'Pike Labs Mocha:\n' + ''.join(f'  {key}: "{value}"\n' for key, value in variables.items())
            + '  modes:\n    dark: {}\n')
