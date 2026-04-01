# Day 15 - Content Research Crew

**84-Day Agentic AI Blueprint | Week 3: Multi-Agent Collaboration**

A 4-agent CrewAI pipeline that takes a topic and produces a researched, written, edited, and SEO-optimized article.

```text
Topic -> Researcher -> Writer -> Editor -> SEO Optimizer -> Publication-Ready Article
```

## The 4 Agents

| # | Agent | Role | Tools | LLM |
|---|-------|------|-------|-----|
| 1 | Researcher | Finds facts, stats, sources | Tavily search | Gemini 3.1 Flash Lite or Ollama qwen2.5 |
| 2 | Writer | Drafts the article | Word counter | Gemini 3.1 Flash Lite or Ollama qwen2.5 |
| 3 | Editor | Refines for clarity and flow | Word counter | Gemini 3.1 Flash Lite or Ollama qwen2.5 |
| 4 | SEO Optimizer | Keywords, meta, score | Keyword density, title analyzer | Gemini 3.1 Flash Lite or Ollama qwen2.5 |

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Pull Ollama models

```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

### 3. Set environment variables

```bash
cp .env.example .env
```

Add these values in `.env`:

- `TAVILY_API_KEY`
- `GOOGLE_API_KEY` for Gemini

### 4. Run

```bash
streamlit run app.py
```

## LLM Selection

The UI now lets you choose the provider directly:

- `Gemini` -> uses `Gemini 3.1 Flash Lite`
- `Ollama` -> uses `qwen2.5:7b`

## Project Structure

```text
day15-content-research-crew/
|-- src/
|   |-- models.py        # Pydantic data models
|   |-- llm_provider.py  # LLM Factory (Ollama + Gemini)
|   |-- tools.py         # Tavily + custom utility tools
|   |-- prompts.py       # All agent system prompts and task descriptions
|   |-- agent.py         # ContentResearchCrew class
|   `-- __init__.py
|-- app.py               # Streamlit UI
|-- requirements.txt
|-- .env.example
`-- README.md
```
