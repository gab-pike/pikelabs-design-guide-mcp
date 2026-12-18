
# ============================================================
# PIKE LABS DESIGN GUIDE MCP
# Dockerfile
# ============================================================

# Use an official lightweight Python image.
# Match the Python version used during local development.
FROM python:3.14-slim

# Prevent Python from generating unnecessary .pyc files.
ENV PYTHONDONTWRITEBYTECODE=1

# Ensure Python output is immediately available in Docker logs.
ENV PYTHONUNBUFFERED=1

# Configure the MCP server for network communication.
ENV MCP_TRANSPORT=streamable-http
ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=5011

# Establish the application's working directory
# inside the Docker container.
WORKDIR /app

# Copy the dependency specification into the container.
COPY requirements.txt .

# Install the application's Python dependencies.
RUN pip install --no-cache-dir -r requirements.txt

# Copy the core application modules.
COPY design.py .
COPY server.py .

# Copy the advanced design toolkit modules.
COPY generators.py .
COPY validators.py .
COPY advanced_tools.py .

# Copy the design specification directory.
COPY data/ ./data/

# Create an unprivileged user for running the application.
RUN useradd --create-home --uid 10001 appuser

# Run the application as this user rather than root.
USER appuser

# Document the network port used by the container.
EXPOSE 5011

# Start the MCP server when the container launches.
CMD ["python", "server.py"]
