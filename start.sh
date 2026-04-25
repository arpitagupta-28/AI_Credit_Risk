#!/bin/bash

# Start Ollama in the background
ollama serve &

# Wait for Ollama to be ready
echo "Waiting for Ollama to start..."
while ! curl -s http://localhost:11434/api/tags > /dev/null; do
    sleep 2
done

# Pull Phi-3.5 specifically
echo "Pulling Phi-3.5 model..."
ollama pull phi3.5

# Start the FastAPI application
echo "Starting Credit Risk API..."
python api.py