# Agentic RAG Workshop - ADK Ollama Integration

This workshop demonstrates how to build and deploy an Agentic RAG (Retrieval-Augmented Generation) system using the Google Agent Development Kit (ADK) with support for both local Ollama models and Vertex AI/Gemini models.

## Project Structure

*   `blog-writer/blogger_agent/`: Core agent implementation.
    *   `agent.py`: Main agent definition with multi-model support.
    *   `config.py`: DEMO_MODE-based configuration with LiteLLM integration.
    *   `sub_agents/`: Sub-agents for planning, writing, editing, and social media.
    *   `.env.ollama`: Configuration for local Ollama mode.
    *   `.env.gemini`: Configuration for Vertex AI/Gemini mode.
*   `Taskfile.yml`: Task automation for common operations.

## Prerequisites

The following are required to run the project:

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) installed
- [Ollama](https://ollama.com/) installed and running (for local mode)
- Ollama models: `gemma4:e4b`, `mxbai-embed-large:335m`

Optional:
- A Google Cloud Project with Vertex AI enabled (for Vertex mode)

## Setup

### 1. Install Dependencies

```bash
uv sync
```

### 2. Pull Ollama Models (for local mode)

```bash
# Pull the LLM
ollama pull gemma4:e4b

# Pull the embedding model
ollama pull mxbai-embed-large:335m
```

### 3. Start Ollama Server (for local mode)

In a separate terminal, start the Ollama server (note that this is not required if Ollama already runs as an app):

```bash
ollama serve
```

Verify it's running:
```bash
curl -X POST http://localhost:11434/api/embed \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mxbai-embed-large:335m",
    "input": "The quick brown fox jumps over the lazy dog."
  }'
```

## Running the Agent

### Local Mode (Ollama)

Run with local Ollama models using LiteLLM:

```bash
DEMO_MODE=local uv run adk web blog-writer
```
### Vertex Mode (Gemini)

Run with Vertex AI/Gemini models:

```bash
DEMO_MODE=vertex uv run adk web blog-writer
```

Or set the environment variable:
```bash
export DEMO_MODE=vertex
uv run adk web blog-writer
```

## Configuration

### Environment Files

The project uses two environment files based on `DEMO_MODE`:

**Local Mode (`.env.ollama`):**
```
DEMO_MODE=local
WORKER_MODEL=ollama/gemma4:e4b
CRITIC_MODEL=ollama/gemma4:e4b
EMBEDDING_MODEL=ollama/mxbai-embed-large:335m
OLLAMA_API_BASE=http://localhost:11434
```

**Vertex Mode (`.env.gemini`):**
```
DEMO_MODE=vertex
WORKER_MODEL=gemini-2.5-flash
CRITIC_MODEL=gemini-2.5-flash
EMBEDDING_MODEL=text-embedding-004
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
```

### DEMO_MODE Switching

The `config.py` file implements automatic environment switching:
- `DEMO_MODE=local` → Loads `.env.ollama` and wraps models with LiteLLM
- `DEMO_MODE=vertex` → Loads `.env.gemini` and uses Gemini models directly

## Key Features

- **Dual Mode Support**: Seamlessly switch between local Ollama and Vertex AI/Gemini
- **Single Source of Truth**: All models use `get_model_wrapper()` for consistent initialization
- **Graceful Degradation**: Local development works without GCP credentials
- **LiteLLM Integration**: Unified interface for both local and cloud models
- **Multi-Agent System**: Coordinated agents for planning, writing, editing, and social media

## Agent Architecture

The system uses multiple agents working together:

1. **interactive_blogger_agent**: Main entry point that coordinates the workflow
2. **robust_blog_planner**: Generates blog post outlines
3. **robust_blog_writer**: Writes technical blog posts
4. **blog_editor**: Refines blog posts based on feedback
5. **social_media_writer**: Generates social media promotion content

Each agent can independently use local or cloud models based on `DEMO_MODE`.

## Using Taskfile

This project uses [Taskfile](https://taskfile.dev/) for task automation:

```bash
# Setup environment
task setup

# Run locally with Ollama
task web-local

# Run with Vertex AI
task web-vertex
```

See `Taskfile.yml` for all available tasks.

## Troubleshooting

### Build Error: "Readme file does not exist: README.md"
This file (`README.md`) is required by the build system as specified in `pyproject.toml`.

### Ollama Connection Error
Ensure Ollama is running and accessible at `http://localhost:11434`:
```bash
# Test connection
curl http://localhost:11434/api/tags
```

### Model Not Found Error
Pull the required Ollama models:
```bash
ollama pull gemma4:e4b
ollama pull mxbai-embed-large:335m
```

### GCP Credentials Error (Local Mode)
Local mode gracefully handles missing GCP credentials. If needed for Vertex mode, set up credentials:
```bash
gcloud auth application-default login
```

## License

This project is based on the [ADK Blogger Agent Sample](https://github.com/google/adk-samples/tree/main/python/agents/blog-writer) and is licensed under the Apache License 2.0.
