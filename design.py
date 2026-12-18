
# ============================================================
# PIKE LABS DESIGN GUIDE MCP
# File: design.py
# ============================================================
#
# PURPOSE:
# This module contains the application logic for our MCP server.
# It contains ordinary Python functions that work independently
# of the MCP protocol.
#
# SOURCE OF TRUTH:
# All design information is retrieved from our JSON specification.
# This allows us to update our design system without rewriting
# the Python functions that retrieve its information.
#
# SEPARATION OF CONCERNS:
# design.py = Data retrieval and application logic
# server.py = MCP communication and tool registration
# ============================================================


# ============================================================
# IMPORTS
# ============================================================

# json allows us to deserialize JSON into Python objects.
import json

# Path allows us to construct portable filesystem paths.
from pathlib import Path


# ============================================================
# FILE PATHS
# ============================================================

# __file__ references the current Python module.
# resolve() converts its path into a resolved absolute path.
# parent retrieves the directory containing the module.
BASE_DIR = Path(__file__).resolve().parent

# Construct the complete path to our JSON design specification.
# The / operator joins individual filesystem path components.
SPEC_PATH = BASE_DIR / "data" / "pikelabs_design_system_specs.json"


# ============================================================
# DATA LOADING
# ============================================================

def load_design_data() -> dict:
    """Load the Pike Labs design specification."""

    # Open the JSON specification in read-only mode.
    # The context manager automatically closes the file
    # when we exit the indented block.
    with open(SPEC_PATH, "r", encoding="utf-8") as file:

        # Deserialize the JSON directly into a Python dictionary.
        design_data = json.load(file)

    # Return the dictionary to whatever called this function.
    return design_data


# Call the function and store its returned dictionary.
#
# Because this variable is defined outside of a function,
# it is available to the other functions in this module.
#
# The specification is loaded once when this module is loaded.
DESIGN_DATA = load_design_data()


# ============================================================
# COLOR FUNCTIONS
# ============================================================

def get_palette() -> dict:
    """Return the complete color palette section."""

    # Retrieve the nested color_palette dictionary.
    return DESIGN_DATA["color_palette"]



def get_color(color_name: str) -> str:
    """Retrieve the hex value of a specified brand color."""

    # color_name is a parameter.
    # It allows the caller to specify which color to retrieve.

    # Normalize the supplied color name.
    # strip() removes leading and trailing whitespace.
    # lower() converts uppercase letters to lowercase.
    color_name = color_name.strip().lower()

    # Retrieve the complete color palette.
    palette = get_palette()

    # These are the three categories containing brand colors.
    categories = [
        "base_layers",
        "text_and_overlays",
        "accents"
    ]

    # Search each color category individually.
    for category in categories:

        # Retrieve the dictionary for the current category.
        colors = palette[category]

        # Check whether the requested color exists.
        if color_name in colors:

            # Store the associated value in a variable.
            color_value = colors[color_name]

            # isinstance() checks the data type of an object.
            #
            # Base layers and text colors are stored as
            # dictionaries containing a hex value and a role.
            #
            # If the value is a dictionary, retrieve only
            # the hexadecimal value from its "hex" key.
            if isinstance(color_value, dict):
                return color_value["hex"]

            # Accent colors are already stored as strings.
            # Return the string directly.
            return color_value

    # If the loop finishes without finding the color,
    # raise an exception explaining what went wrong.
    raise ValueError(f"Unknown brand color: {color_name}")


def get_semantic_colors() -> dict:
    """Return the semantic color roles and rules."""

    return DESIGN_DATA["semantic_color_roles"]


# ============================================================
# TYPOGRAPHY FUNCTIONS
# ============================================================

def get_typography() -> dict:
    """Return the complete typography specification."""

    return DESIGN_DATA["typography"]


# ============================================================
# SPACING AND COMPONENT FUNCTIONS
# ============================================================

def get_spacing() -> dict:
    """Return spacing and shape specifications."""

    return DESIGN_DATA["spacing_and_shape"]


def get_component_patterns() -> dict:
    """Return design specifications for UI components."""

    return DESIGN_DATA["component_patterns"]


# ============================================================
# PLATFORM AND DESIGN RULE FUNCTIONS
# ============================================================

def get_platform_guidance() -> dict:
    """Return platform-specific design guidance."""

    return DESIGN_DATA["platform_guidance"]


def get_design_rules() -> dict:
    """Return mandatory design rules."""

    return DESIGN_DATA["hard_rules"]


def get_css_properties() -> dict:
    """Return CSS custom properties and styling tokens."""

    return DESIGN_DATA["css_custom_properties"]


def get_full_specification() -> dict:
    """Return the complete Pike Labs design specification."""

    return DESIGN_DATA


# ============================================================
# LOCAL TESTING
# ============================================================

# __name__ is a special Python variable.
#
# When we execute design.py directly, Python assigns it
# the value "__main__".
#
# When server.py imports this module, Python assigns it
# the module's name instead.
#
# This conditional allows us to run tests directly without
# executing those tests when our MCP server imports the module.

if __name__ == "__main__":

    print("\nPIKE LABS DESIGN GUIDE")
    print("=" * 40)

    # Test whether individual colors can be retrieved.
    print("\nCOLOR LOOKUP TESTS")
    print("Mauve:", get_color("mauve"))
    print("Green:", get_color("green"))
    print("Peach:", get_color("peach"))

    # Test whether capitalization and whitespace are handled.
    print("Normalized input:", get_color("  MAUVE  "))

    # Test retrieval of specification sections.
    print("\nPALETTE CATEGORIES")
    print(list(get_palette().keys()))

    print("\nTYPOGRAPHY SECTIONS")
    print(list(get_typography().keys()))

    print("\nDESIGN RULES")
    print(get_design_rules())

    print("\nTesting complete.")
