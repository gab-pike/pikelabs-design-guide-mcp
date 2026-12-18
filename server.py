
# ============================================================
# PIKE LABS DESIGN GUIDE MCP
# File: server.py
# Version: 0.1.0
# MCP Python SDK: 2.3.0
# ============================================================
#
# PURPOSE:
# This module exposes our design.py functions as MCP tools.
#
# RESPONSIBILITIES:
# - Initialize the MCP server.
# - Register tools that AI clients can discover.
# - Receive tool requests from MCP clients.
# - Call the appropriate functions in design.py.
# - Return the requested information to the client.
#
# SEPARATION OF CONCERNS:
# server.py handles MCP communication.
# design.py handles data retrieval and application logic.
# The JSON specification contains our actual design information.
# ============================================================


# ============================================================
# IMPORTS
# ============================================================

# Import MCPServer from the official MCP Python SDK.
#
# In SDK version 2.x, MCPServer replaces the FastMCP class
# previously used in SDK version 1.x.
from mcp.server.mcpserver import MCPServer

# Import our own local Python module.
#
# This allows us to access the functions defined in design.py
# by referencing them as design.function_name().
import design

# Import the registration function for our advanced MCP tools.
from advanced_tools import register_tools


# ============================================================
# SERVER INITIALIZATION
# ============================================================

# Create an instance of the MCPServer class.
#
# The variable "mcp" represents our MCP server object.
#
# name: Identifies our server to connected MCP clients.
# version: Identifies the version of our own server,
#          independently of the installed MCP SDK version.
# instructions: Explain the purpose of the server and guide
#               AI clients on when to use its tools.

mcp = MCPServer(
    name="Pike Labs Design Guide",
    version="0.2.0",
    instructions=(
        "Provides the official Pike Labs design system. "
        "Use these tools when designing or developing "
        "Pike Labs applications, websites, dashboards, "
        "Home Assistant interfaces, or ESPHome displays. "
        "Follow the supplied design rules, color palette, "
        "typography, spacing, and platform-specific guidance. "
        "Consult the relevant design specifications before "
        "generating or modifying user interfaces. "
        "Prefer specialized tools over retrieving the entire "
        "specification when only specific information is needed."
    )
)


# ============================================================
# TOOL REGISTRATION
# ============================================================
#
# @mcp.tool() is called a decorator.
#
# A decorator modifies or extends the behavior of a function.
# This particular decorator registers the function beneath it
# as a discoverable MCP tool.
#
# FastMCP was renamed to MCPServer in SDK version 2.x,
# but the tool decorator remains available.
#
# The SDK uses the following information to describe a tool:
#
# Function name: Identifies the tool.
# Parameters: Define the arguments accepted by the tool.
# Type hints: Describe expected input and output data types.
# Docstring: Explains the purpose of the tool to AI clients.
# Return value: Contains the information sent back to the client.
#
# The functions below are called wrapper functions because
# they delegate the actual work to functions in design.py.
# ============================================================


# ============================================================
# COLOR TOOLS
# ============================================================

@mcp.tool()
def get_color(color_name: str) -> str:
    """
    Retrieve the hexadecimal value of a Pike Labs brand color.

    Accepts Catppuccin Mocha color names such as mauve,
    green, peach, base, crust, text, or lavender.

    Use this tool when the exact hex value of an individual
    brand color is needed.
    """

    # Pass the supplied color_name argument to design.py.
    #
    # The application logic in design.py handles:
    # - Normalizing the supplied color name.
    # - Searching the color palette categories.
    # - Retrieving the corresponding hexadecimal value.
    # - Raising an error if the color does not exist.
    #
    # Return the result to the MCP client.
    return design.get_color(color_name)


@mcp.tool()
def get_palette() -> dict:
    """
    Retrieve the complete Pike Labs Catppuccin Mocha palette.

    Includes base layers, text colors, overlays, accent colors,
    and elevation guidance.

    Use this tool when multiple brand colors are needed or
    when establishing the color scheme of a new interface.
    """

    # Retrieve the complete color palette dictionary.
    return design.get_palette()


@mcp.tool()
def get_semantic_colors() -> dict:
    """
    Retrieve Pike Labs semantic color roles and rules.

    Use this tool to determine which colors should represent
    primary actions, secondary actions, warnings, errors,
    success, information, temperature, data, and other
    meaningful interface states.
    """

    # Retrieve the semantic color specification.
    return design.get_semantic_colors()


# ============================================================
# TYPOGRAPHY TOOLS
# ============================================================

@mcp.tool()
def get_typography() -> dict:
    """
    Retrieve the Pike Labs typography specification.

    Includes font families, font sizes, typography hierarchy,
    font hosting guidance, and platform-specific exceptions.

    Use this tool when styling headings, body text, labels,
    code blocks, or other textual interface elements.
    """

    # Retrieve the typography dictionary.
    return design.get_typography()


# ============================================================
# SPACING AND SHAPE TOOLS
# ============================================================

@mcp.tool()
def get_spacing() -> dict:
    """
    Retrieve Pike Labs spacing and shape specifications.

    Includes spacing, sizing, padding, margins, border radius,
    and related layout guidance.

    Use this tool when determining the dimensions and spacing
    of interface elements.
    """

    # Retrieve spacing and shape information.
    return design.get_spacing()


# ============================================================
# COMPONENT DESIGN TOOLS
# ============================================================

@mcp.tool()
def get_component_patterns() -> dict:
    """
    Retrieve Pike Labs component design patterns.

    Use this tool when designing buttons, cards, panels,
    navigation elements, or other reusable UI components.

    Follow the supplied patterns to maintain visual consistency
    across Pike Labs applications and interfaces.
    """

    # Retrieve the component design specification.
    return design.get_component_patterns()


# ============================================================
# PLATFORM-SPECIFIC DESIGN TOOLS
# ============================================================

@mcp.tool()
def get_platform_guidance() -> dict:
    """
    Retrieve platform-specific Pike Labs design guidance.

    Use this tool when developing interfaces for Home Assistant,
    ESPHome, self-hosted applications, websites, Wiki.js,
    or other platforms covered by the design specification.

    Platform-specific exceptions should be respected when
    applying the general Pike Labs design system.
    """

    # Retrieve platform-specific design instructions.
    return design.get_platform_guidance()


# ============================================================
# DESIGN RULES
# ============================================================

@mcp.tool()
def get_design_rules() -> dict:
    """
    Retrieve mandatory Pike Labs design rules.

    Includes required design practices and prohibited styling
    decisions.

    Consult these rules before generating, modifying, or
    reviewing a Pike Labs user interface.
    """

    # Retrieve the mandatory design rules.
    return design.get_design_rules()


# ============================================================
# CSS AND STYLING TOOLS
# ============================================================

@mcp.tool()
def get_css_properties() -> dict:
    """
    Retrieve Pike Labs CSS custom properties and styling tokens.

    Includes reusable color variables, canonical CSS,
    Python color references, ESPHome color specifications,
    and related formatting guidance.

    Use this tool when implementing the Pike Labs design
    system in code.
    """

    # Retrieve the CSS and styling specification.
    return design.get_css_properties()


# ============================================================
# COMPLETE DESIGN SPECIFICATION
# ============================================================

@mcp.tool()
def get_full_specification() -> dict:
    """
    Retrieve the complete Pike Labs design specification.

    Includes all available design information, color palettes,
    semantic roles, typography, spacing, component patterns,
    CSS properties, platform guidance, and mandatory rules.

    Use this tool when comprehensive design context is needed,
    such as when beginning a new application or performing
    a complete design review.

    For smaller tasks, prefer the individual specialized tools
    to reduce unnecessary context consumption.
    """

    # Retrieve the entire design specification dictionary.
    return design.get_full_specification()


# ============================================================
# REGISTER ADVANCED DESIGN TOOLS
# ============================================================

# Attach the nine additional tools to our existing MCP server.
# This allows us to organize tool definitions in separate modules
# without creating multiple independent MCP servers.

register_tools(mcp)


# ============================================================
# SERVER ENTRY POINT
# ============================================================

# os is a standard Python library that allows us to interact
# with the operating system and read environment variables.
import os

if __name__ == "__main__":

    # Read configuration from environment variables.
    # The second argument is the default value used when
    # the environment variable has not been defined.

    TRANSPORT = os.getenv("MCP_TRANSPORT", "stdio")
    HOST = os.getenv("MCP_HOST", "127.0.0.1")
    PORT = int(os.getenv("MCP_PORT", "5011"))

    # STDIO is used for local development and testing.
    if TRANSPORT == "stdio":
        mcp.run(transport="stdio")

    # Streamable HTTP allows MCP clients on our network
    # to communicate with the server over HTTP.
    elif TRANSPORT == "streamable-http":

        mcp.run(
            transport="streamable-http",
            host=HOST,
            port=PORT,
            streamable_http_path="/mcp",

            # Return tool responses in JSON format.
            json_response=True,

            # Our tools are read-only and do not require
            # persistent client sessions.
            stateless_http=True
        )

    # Reject unsupported transport configurations.
    else:
        raise ValueError(
            f"Unsupported MCP transport: {TRANSPORT}"
        )
