FROM python:3.13-slim

# 1. Install curl and dependencies for Ollama
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 2. Install Ollama binary
RUN curl -L https://ollama.com/download/ollama-linux-amd64 -o /usr/bin/ollama && chmod +x /usr/bin/ollama

# 3. Set environment variable for Ollama to store models in a specific directory
ENV OLLAMA_MODELS=/root/.ollama/models

# 4. Pull the model during BUILD so it is part of the image
# We start the server, pull the model, then kill the server
RUN ollama serve & sleep 5 && ollama pull llama3

WORKDIR /app

# 5. Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy project files
COPY . .

# 7. Expose ports
EXPOSE 8000
EXPOSE 7860

# 8. Optimized startup script
# We need to start Ollama in the background again at runtime
CMD ["sh", "-c", "ollama serve & sleep 5 && python api.py & streamlit run app_ui.py --server.port 7860 --server.address 0.0.0.0"]