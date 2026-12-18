"""Static design checks. No source code is executed by these validators."""
import colorsys
import math
import re

import tinycss2
from tinycss2.color4 import parse_color

import design
from generators import palette

# Bound input size and nesting to avoid excessive work on a network server.
MAX_CODE_LENGTH = 100_000
MAX_DEPTH = 32


def _check_size(code: str) -> None:
    if len(code) > MAX_CODE_LENGTH:
        raise ValueError(f'Input exceeds {MAX_CODE_LENGTH} characters.')


def _color(value):
    """Convert CSS sRGB/HSL colors into (hex, alpha); None means unresolved."""
    try:
        color = parse_color(value)
        if color is None or isinstance(color, str):
            return None
        coords = color.coordinates
        if color.space == 'hsl':
            h, s, l = coords
            coords = colorsys.hls_to_rgb((h % 360) / 360, l / 100, s / 100)
        elif color.space != 'srgb':
            return None
        if any(x is None or not math.isfinite(x) for x in coords):
            return None
        if any(x < 0 or x > 1 for x in coords) or color.alpha is None:
            return None
        hex_color = '#' + ''.join(f'{round(x * 255):02x}' for x in coords)
        return hex_color, color.alpha
    except (ValueError, TypeError, OverflowError):
        return None


def _resolve_color(value: str) -> str:
    """Resolve a palette name or opaque 8-bit sRGB hexadecimal color."""
    value = value.strip().lower()
    name = re.sub(r'[ _-]', '', value.removeprefix('--'))
    if name in palette():
        return palette()[name]
    if re.fullmatch(r'[0-9a-f]{6}', value):
        value = '#' + value
    if not re.fullmatch(r'#[0-9a-f]{3}(?:[0-9a-f]{3})?', value):
        raise ValueError('Use a palette name or opaque #RGB/#RRGGBB hex. Alpha requires a known background.')
    parsed = _color(value)
    if not parsed or parsed[1] != 1:
        raise ValueError('Invalid opaque hex color.')
    return parsed[0]


def _rgb(value: str) -> tuple[int, int, int]:
    return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))


def _nearest(value: str) -> dict:
    # A simple RGB-distance suggestion, not a semantic recommendation.
    rgb = _rgb(value)
    name, hex_color = min(palette().items(), key=lambda item: sum(
        (a-b)**2 for a, b in zip(rgb, _rgb(item[1]))))
    return {'name': name, 'hex': hex_color}


def _luminance(value: str) -> float:
    # WCAG relative luminance: convert encoded sRGB to linear light first.
    channels = [x / 255 for x in _rgb(value)]
    linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055)**2.4 for x in channels]
    return sum(x * weight for x, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def check_contrast(foreground: str, background: str) -> dict:
    """Compare two opaque colors against WCAG AA/AAA text thresholds."""
    fg, bg = _resolve_color(foreground), _resolve_color(background)
    lighter, darker = sorted((_luminance(fg), _luminance(bg)), reverse=True)
    ratio = (lighter + 0.05) / (darker + 0.05)
    # Compare the full-precision number, not the displayed rounded ratio.
    compliant = {'AA_normal': ratio >= 4.5, 'AA_large': ratio >= 3,
                 'AAA_normal': ratio >= 7, 'AAA_large': ratio >= 4.5,
                 'non_text_3_to_1': ratio >= 3}
    best = sorted(palette().items(), key=lambda p: (
        (max(_luminance(p[1]), _luminance(bg)) + 0.05) /
        (min(_luminance(p[1]), _luminance(bg)) + 0.05)), reverse=True)
    return {'foreground': fg, 'background': bg, 'ratio': round(ratio, 4),
            'thresholds': compliant,
            'large_text_definition': 'At least 18pt regular or 14pt bold.',
            'brand_foreground': fg in palette().values(), 'brand_background': bg in palette().values(),
            'suggested_foreground': {'name': best[0][0], 'hex': best[0][1]} if ratio < 4.5 else None,
            'scope': 'Opaque 8-bit sRGB pair only; not a full accessibility audit.'}


def _issue(code: str, line: int, message: str, **extra) -> dict:
    return {'code': code, 'line': line, 'message': message, **extra}


def _check_literal(value: str, parsed, line: int, issues: list, warnings: list) -> None:
    if not parsed:
        warnings.append(_issue('unresolved_color', line, 'Color could not be resolved as sRGB.', value=value))
        return
    hex_color, alpha = parsed
    # Fully transparent colors have no visible RGB contribution.
    if alpha == 0:
        return
    if hex_color not in palette().values():
        issues.append(_issue('off_palette', line, 'Color is outside the Pike Labs palette.',
                             value=value, normalized=hex_color, suggestion=_nearest(hex_color)))
    elif alpha != 1:
        # Alpha is allowed for status badges, but must be assessed in context.
        warnings.append(_issue('alpha_context', line, 'Palette color uses opacity; review its role and composited contrast.', value=value))


def _report(issues: list, warnings: list, scope: str, checked: int) -> dict:
    return {'passed': not issues, 'status': 'violations' if issues else ('review' if warnings or not checked else 'no_detected_violations'),
            'checked_colors': checked, 'issues': issues, 'warnings': warnings, 'scope': scope}


# Generic scanner detects explicit color notation in Python, YAML, JS, HTML,
# C++ etc. It intentionally does not treat every word 'red' as a color.
_EXPLICIT = re.compile(r'(?<![\w#])#[0-9a-fA-F]{3,8}(?![\w])|(?<!\w)0x[0-9a-fA-F]{6}(?!\w)|\bhex:\s*[\"\']?([0-9a-fA-F]{6})(?!\w)|\b(?:rgba?|hsla?)\([^()\n]*\)', re.I)


def validate_colors(code: str, language: str = 'generic') -> dict:
    """Check explicit color literals; use language='css' for parsed CSS."""
    _check_size(code)
    if language.strip().lower() == 'css':
        return _css_report(code, enforce_rules=False)
    if language.strip().lower() != 'generic':
        raise ValueError("language must be 'generic' or 'css'.")
    issues, warnings = [], []
    count = 0
    for match in _EXPLICIT.finditer(code):
        literal = match.group()
        if match.group(1):
            literal = '#' + match.group(1)
        elif literal.lower().startswith('0x'):
            literal = '#' + literal[2:]
        if literal.startswith('#') and len(literal) not in (4, 5, 7, 9):
            continue
        count += 1
        _check_literal(literal, _color(literal), code.count('\n', 0, match.start()) + 1, issues, warnings)
    if not count:
        warnings.append(_issue('no_colors_found', 1, 'No supported explicit color literals found.'))
    return _report(issues, warnings, 'Generic literal scan: may include comments or non-color hex numbers; does not evaluate variables, named colors, or code.', count)


# CSS parsing is structural: comments, selectors and URL strings are not
# interpreted as colors. Only declaration values are inspected.
_COLOR_FUNCTIONS = {'rgb', 'rgba', 'hsl', 'hsla', 'hwb', 'lab', 'lch', 'oklab', 'oklch', 'color', 'color-mix', 'light-dark', 'device-cmyk'}
_SHADOWS = {'box-shadow', 'text-shadow'}


def _css_report(css: str, enforce_rules: bool) -> dict:
    _check_size(css)
    issues, warnings = [], []
    count = 0
    tokens = design.get_css_properties()['tokens']
    # Canonical references are only assumed for direct same-block checks.
    canonical = {k: v for k, v in tokens.items() if v.startswith('#')}
    canonical.update({f'--role-{k.replace("_", "-")}': palette()[v['color']]
                      for k, v in design.get_semantic_colors()['roles'].items()})
    accent_values = {palette()[k] for k in design.get_palette()['accents']}
    noncolor_values = {k: v for k, v in tokens.items() if k not in canonical}
    noncolor_values.update({f'--{key}': entry['value'] for key, entry in design.get_spacing()['tokens'].items()})
    noncolor_tokens = set(noncolor_values)
    blocks = []
    seen_override = set()

    def collect(nodes, depth=0):
        if depth > MAX_DEPTH:
            warnings.append(_issue('depth_limit', 1, 'Nested CSS exceeds analysis limit.'))
            return
        declarations = []
        for node in nodes:
            if node.type == 'error':
                issues.append(_issue('css_parse_error', node.source_line, node.message))
            elif node.type == 'declaration':
                declarations.append(node)
            elif node.type in ('qualified-rule', 'at-rule') and node.content is not None:
                collect(tinycss2.parse_blocks_contents(node.content, skip_comments=True, skip_whitespace=True), depth+1)
            elif node.type == 'at-rule' and node.lower_at_keyword == 'import':
                warnings.append(_issue('external_import', node.source_line, 'Imported CSS is not evaluated.'))
        if declarations:
            blocks.append(declarations)

    collect(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True))

    def significant(values):
        return [v for v in values if v.type not in ('whitespace', 'comment')]

    # Record canonical overrides before resolving any variables.
    for block in blocks:
        for decl in block:
            raw = tinycss2.serialize(decl.value).strip()
            if decl.name in noncolor_values and enforce_rules:
                # Ignore formatting whitespace, but preserve the specified token value.
                expected = noncolor_values[decl.name]
                def compact(value):
                    return [token.serialize() for token in tinycss2.parse_component_value_list(value)
                            if token.type not in ('whitespace', 'comment')]
                if compact(raw) != compact(expected):
                    issues.append(_issue('design_token_override', decl.source_line, 'Canonical typography or spacing token was changed.', property=decl.name, expected=expected, value=raw))
            if decl.name not in canonical:
                continue
            parsed = _color(raw)
            alias = re.fullmatch(r'var\(\s*(--[\w-]+)\s*\)', raw)
            matches = (parsed == (canonical[decl.name], 1) or
                       (alias and alias[1] != decl.name and canonical.get(alias[1]) == canonical[decl.name]))
            if not matches:
                seen_override.add(decl.name)
                if enforce_rules:
                    issues.append(_issue('canonical_token_override', decl.source_line, 'Canonical color token was changed.', property=decl.name, expected=canonical[decl.name], value=raw))

    def single_color(values):
        values = significant(values)
        if len(values) != 1:
            return None
        token = values[0]
        if token.type == 'function' and token.lower_name == 'var':
            args = significant(token.arguments)
            if len(args) == 1 and args[0].type == 'ident' and not seen_override:
                result = canonical.get(args[0].value)
                return (result, 1) if result else None
            return None
        return _color(token)

    def inspect(values, depth=0):
        nonlocal count
        if depth > MAX_DEPTH:
            warnings.append(_issue('depth_limit', 1, 'Nested CSS values exceed analysis limit.'))
            return
        for token in values:
            kind = token.type
            if kind == 'hash':
                if len(token.value) in (3, 4, 6, 8) and re.fullmatch(r'[0-9a-fA-F]+', token.value):
                    count += 1
                    _check_literal(token.serialize(), _color(token), token.source_line, issues, warnings)
            elif kind == 'ident':
                parsed = _color(token)
                if parsed:
                    count += 1
                    _check_literal(token.value, parsed, token.source_line, issues, warnings)
                elif token.lower_value == 'currentcolor':
                    warnings.append(_issue('dynamic_color', token.source_line, 'currentColor depends on the cascade.'))
            elif kind == 'function':
                name = token.lower_name
                if name == 'url':
                    continue
                if name in _COLOR_FUNCTIONS:
                    count += 1
                    _check_literal(token.serialize(), _color(token), token.source_line, issues, warnings)
                elif name == 'var':
                    args = significant(token.arguments)
                    if not (len(args) == 1 and args[0].type == 'ident' and (args[0].value in noncolor_tokens or (args[0].value in canonical and not seen_override))):
                        warnings.append(_issue('dynamic_variable', token.source_line, 'Variable or fallback requires cascade review.', value=token.serialize()))
                        # Scan fallback literals, but not the custom property name.
                        inspect(token.arguments[1:], depth+1)
                else:
                    if enforce_rules and name == 'drop-shadow':
                        issues.append(_issue('drop_shadow', token.source_line, 'Use elevation layers and borders, not drop shadows.'))
                    inspect(token.arguments, depth+1)
            elif kind == 'error':
                issues.append(_issue('css_parse_error', token.source_line, token.message))

    for block in blocks:
        for decl in block:
            # Color names are only meaningful in color-bearing properties.
            # Other declarations still get checked for forbidden shadow effects.
            prop = decl.lower_name
            raw = tinycss2.serialize(decl.value).strip()
            if enforce_rules and prop in _SHADOWS and raw.lower() != 'none':
                issues.append(_issue('shadow', decl.source_line, 'Use layer elevation and borders, not shadows.', property=prop))
            color_property = (prop.startswith('--') or 'color' in prop or prop.startswith(('background', 'border', 'outline', 'text-decoration', 'column-rule')) or prop in ('fill', 'stroke', 'box-shadow', 'text-shadow', 'filter', 'backdrop-filter', 'caret'))
            if color_property:
                inspect(decl.value)
        if not enforce_rules:
            continue
        # Only compare direct color/background declarations within one block.
        # Do not pretend to evaluate selectors, inheritance, or the browser cascade.
        foreground = [d for d in block if d.lower_name == 'color']
        backgrounds = [d for d in block if d.lower_name in ('background', 'background-color')]
        if len(foreground) == len(backgrounds) == 1:
            fg, bg = single_color(foreground[0].value), single_color(backgrounds[0].value)
            if fg and bg and fg[1] == bg[1] == 1:
                if bg[0] in accent_values and fg[0] != palette()['crust']:
                    issues.append(_issue('accent_fill_text', foreground[0].source_line, 'Opaque accent fills require Crust text.', expected=palette()['crust'], value=fg[0]))
                result = check_contrast(fg[0], bg[0])
                if not result['thresholds']['AA_normal']:
                    warnings.append(_issue('contrast_review', foreground[0].source_line, 'Declared color pair fails AA for normal text; review font size and computed styles.', ratio=result['ratio']))
    if not count:
        warnings.append(_issue('no_literal_colors', 1, 'No explicit color literals were evaluated; token references may still be present.'))
    return _report(issues, warnings, 'Static CSS check only: not a browser, full grammar validator, cascade resolver, or screen-level accent/semantic audit. Canonical references assume the Pike Labs token definitions.', count)


def validate_css(css: str) -> dict:
    """Check parsed CSS for palette, shadow, token and direct contrast issues."""
    return _css_report(css, enforce_rules=True)
