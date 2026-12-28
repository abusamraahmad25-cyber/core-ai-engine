# Core AI Workflow Engine (Python)

A lightweight Python AI workflow engine featuring intent routing, local knowledge-base retrieval (.md/.txt), conversation memory, and OpenAI-compatible API support.

## Project Structure
- main.py: CLI entry point for interactive sessions.
- workflow_engine.py: Core routing, retrieval, and LLM execution pipeline.
- config.py: API endpoint, model name, and environment settings.
- knowledge.md: Sample local knowledge base document.
- requirements.txt: Python dependencies.

## Quick Start
1. Install dependencies: pip install -r requirements.txt
2. Set your API key: $env:OPENAI_API_KEY="your-api-key-here"
3. Run the engine: python main.py
