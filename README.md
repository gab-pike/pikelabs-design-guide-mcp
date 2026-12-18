# Pike Labs Design Guide MCP

A read-only Model Context Protocol (MCP) server providing
AI development agents with the official Pike Labs design
system and Catppuccin Mocha styling specifications.

## Features

- Brand color lookup
- Complete Catppuccin Mocha color palette
- Semantic color roles
- Typography specifications
- Spacing and shape guidelines
- Component design patterns
- Platform-specific design guidance
- Mandatory design rules
- CSS custom properties
- Complete design specification retrieval

## Architecture

- `design.py` — Application logic and data retrieval
- `server.py` — MCP server and tool registration
- `data/` — JSON design specification
- `Dockerfile` — Container build configuration
- `compose.yaml` — Local Docker deployment configuration

## Available Tools

| Tool                   | Description                         |
| ---------------------- | ----------------------------------- |
| get_color              | Retrieve an individual brand color  |
| get_palette            | Retrieve the complete color palette |
| get_semantic_colors    | Retrieve semantic color assignments |
| get_typography         | Retrieve typography specifications  |
| get_spacing            | Retrieve spacing and shape rules    |
| get_component_patterns | Retrieve component design patterns  |
| get_platform_guidance  | Retrieve platform-specific guidance |
| get_design_rules       | Retrieve mandatory design rules     |
| get_css_properties     | Retrieve CSS styling tokens         |
| get_full_specification | Retrieve the complete design system |

## Local Development

Requires Python 3.14 and MCP Python SDK 2.3.0.

Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run using STDIO:

```bash
python server.py
```

Run using Streamable HTTP:

```bash
MCP_TRANSPORT=streamable-http python server.py
```

## Docker Deployment

```bash
docker compose up -d --build
```

## MCP Endpoint

http://localhost:5011/mcp

## Environment Variables

| Variable      | Default   |
| ------------- | --------- |
| MCP_TRANSPORT | stdio     |
| MCP_HOST      | 127.0.0.1 |
| MCP_PORT      | 5011      |

## Container Registry

ghcr.io/gab-pike/pikelabs-design-guide-mcp:latest

## Security

This server provides read-only design information and is
intended for use on a trusted local network.

## Project Status

Version 0.1.0 - Initial release
