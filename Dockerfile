# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Install system dependencies and curl for Ollama
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama
RUN curl -L https://ollama.com/download/ollama-linux-amd64 -o /usr/bin/ollama && \
    chmod +x /usr/bin/ollama

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Copy and set permissions for the startup script
COPY start.sh .
RUN chmod +x start.sh

# Expose the ports for FastAPI (8000) and Ollama (11434)
EXPOSE 8000 11434

# Use the startup script to launch everything
ENTRYPOINT ["./start.sh"]