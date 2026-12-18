"""Run from project root: python -m unittest -v test_advanced_tools."""
import ast
import unittest

import generators as g
import validators as v
from advanced_tools import register_tools


class DesignTests(unittest.TestCase):
    def test_palette(self):
        self.assertEqual(len(g.palette()), 26)
        self.assertEqual(g.palette()['base'], '#1e1e2e')
        self.assertEqual(g.semantic_colors()['primary'], '#cba6f7')

    def test_generate_css(self):
        css = g.generate_css()
        self.assertIn('--mauve: #cba6f7;', css)
        self.assertIn('.button-primary', css)
        self.assertNotIn('.button-primary', g.generate_css(False))
        self.assertEqual(v.validate_css(css)['issues'], [])

    def test_python_theme(self):
        # Parse the generated Python without executing it.
        tree = ast.parse(g.generate_python_theme())
        constants = {node.targets[0].id: ast.literal_eval(node.value)
                     for node in tree.body if isinstance(node, ast.Assign)}
        self.assertEqual(constants['COLORS'], g.palette())
        self.assertEqual(constants['SIZES_PX']['radius-lg'], 16)

    def test_esphome(self):
        yaml_text = g.generate_esphome_colors()
        self.assertIn('id: ctp_text\n    hex: "CDD6F4"', yaml_text)
        self.assertIn('id: ctp_base\n    hex: "1E1E2E"', yaml_text)
        self.assertEqual(yaml_text.count('  - id:'), 26)

    def test_ha(self):
        yaml_text = g.generate_ha_theme()
        self.assertIn('Pike Labs Mocha:', yaml_text)
        self.assertIn('primary-color: "#cba6f7"', yaml_text)
        self.assertIn('ha-card-box-shadow: "none"', yaml_text)

    def test_component_and_platform(self):
        self.assertEqual(g.get_component_pattern('Primary Button')['component'], 'primary_button')
        self.assertFalse(g.get_component_pattern('unknown')['found'])
        self.assertEqual(g.get_platform_rules('Wiki.js')['platform'], 'wiki_js')
        self.assertIn('green anchor', g.get_platform_rules('Wiki.js')['specification']['rules'])
        self.assertEqual(g.get_platform_rules('Home Assistant')['platform'], 'home_assistant_mushroom')

    def test_generic_literals(self):
        result = v.validate_colors('color = "#ff0000"\nhex: "CBA6F7"\ncolor = 0x1E1E2E')
        self.assertEqual(result['checked_colors'], 3)
        self.assertEqual(len(result['issues']), 1)
        self.assertEqual(result['issues'][0]['line'], 1)
        self.assertEqual(result['issues'][0]['suggestion']['name'], 'red')
        self.assertEqual(v.validate_colors('no literal')['status'], 'review')

    def test_css_literals(self):
        result = v.validate_colors('/* #ffffff */ #fff { color: rgb(255 0 0); background: #1e1e2e; }', 'css')
        self.assertEqual(result['checked_colors'], 2)
        self.assertEqual(len(result['issues']), 1)
        self.assertEqual(result['issues'][0]['normalized'], '#ff0000')

    def test_css_rules(self):
        css = '.bad { background: #cba6f7; color: white; box-shadow: 0 2px #000; }'
        result = v.validate_css(css)
        self.assertFalse(result['passed'])
        self.assertTrue({'off_palette', 'shadow', 'accent_fill_text'} <= {i['code'] for i in result['issues']})
        self.assertIn('contrast_review', {i['code'] for i in result['warnings']})
        self.assertFalse(v.validate_css(':root { --mauve: #89b4fa; }')['passed'])
        self.assertFalse(v.validate_css(':root { --radius-lg: 99px; }')['passed'])
        self.assertFalse(v.validate_css('@media (min-width: 1px) {.x {color: white;}}')['passed'])
        self.assertTrue(v.validate_css('.x { color: #11111b; background: #cba6f7; box-shadow: none; }')['passed'])

    def test_contrast(self):
        self.assertEqual(v.check_contrast('#000', '#fff')['ratio'], 21.0)
        self.assertEqual(v.check_contrast('base', 'base')['ratio'], 1.0)
        self.assertTrue(v.check_contrast('crust', 'mauve')['thresholds']['AAA_normal'])
        self.assertFalse(v.check_contrast('mauve', 'lavender')['thresholds']['AA_normal'])
        with self.assertRaises(ValueError):
            v.check_contrast('#1234', 'base')

    def test_registration(self):
        # Test our registration glue independently of SDK/network startup.
        # The real MCP server is tested separately in Inspector.
        class FakeMCP:
            def __init__(self): self.tools = {}
            def tool(self):
                def decorator(fn):
                    self.tools[fn.__name__] = fn
                    return fn
                return decorator
        fake = FakeMCP()
        register_tools(fake)
        self.assertEqual(set(fake.tools), {'generate_css', 'generate_python_theme', 'generate_esphome_colors', 'generate_ha_theme', 'get_component_pattern', 'get_platform_rules', 'validate_colors', 'validate_css', 'check_contrast'})
        self.assertEqual(fake.tools['check_contrast']('base', 'base')['ratio'], 1.0)


if __name__ == '__main__':
    unittest.main()
