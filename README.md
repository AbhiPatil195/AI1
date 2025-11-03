# Agentic Research & Execution Hub

A goal-driven, multimodal AI operator that plans tasks, selects appropriate MCP tools, executes workflows, verifies results, and delivers auditable outputs.

## 🎯 Core Capabilities

### 1. **Planner & Tool Arbiter**
- Converts user goals into structured execution plans (subtasks)
- Intelligently selects and routes to appropriate MCP tools
- Iterates on weak results with retry and refinement logic

### 2. **Multimodal Retrieval**
- **Text**: Web search, local documents, code repositories
- **Vision**: Parse images, PDF tables, diagrams; chart extraction
- **Audio**: Summarize and quote from uploaded recordings

### 3. **Verification Loop**
- Cross-checks sources for consistency
- Highlights uncertainty and missing evidence
- Computes confidence scores for claims

### 4. **Provenance & Replay**
- Every execution step is logged with tool call arguments and outputs
- Full citation tracking for all sources
- Audit trail enables replay and debugging

### 5. **Delivery Actions**
- Export to Google Docs, Notion, Markdown
- Generate slides and charts
- Send emails and create calendar events via MCP tools

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER REQUEST                              │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              CONTROLLER AGENT (Planner/Arbiter)             │
│  - Breaks down goals into subtasks                          │
│  - Routes to specialist agents                              │
│  - Manages execution flow & dependencies                    │
└─────────────┬───────────────────────────────────────────────┘
              │
              ├──────────────┬──────────────┬─────────────────┐
              ▼              ▼              ▼                 ▼
    ┌─────────────┐  ┌─────────────┐  ┌──────────┐  ┌────────────┐
    │  ANALYST    │  │  VERIFIER   │  │ FORMATTER│  │  EXECUTOR  │
    │   AGENT     │  │   AGENT     │  │  AGENT   │  │   AGENT    │
    └──────┬──────┘  └──────┬──────┘  └────┬─────┘  └─────┬──────┘
           │                │               │              │
           └────────────────┴───────────────┴──────────────┘
                                     │
                                     ▼
           ┌─────────────────────────────────────────────────┐
           │          MCP TOOL INTEGRATION LAYER             │
           ├─────────────────────────────────────────────────┤
           │  web.* │ files.* │ vector.* │ viz.* │ mail.*   │
           └─────────────────────────────────────────────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    ▼                ▼                ▼
           ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
           │  Short-term  │  │  Long-term   │  │  Provenance  │
           │  Scratchpad  │  │  Vector DB   │  │    Store     │
           └──────────────┘  └──────────────┘  └──────────────┘
```

## 🛠️ MCP Tool Surface

### Web Tools
- `web.search`: Search the web with recency filters
- `web.open`: Open and extract content from URLs
- `web.extract_table`: Parse tables from web pages

### File Tools
- `files.read`: Read local files
- `files.write`: Write output files
- `files.convert_pdf_to_images`: Extract images from PDFs

### Vector/RAG Tools
- `vector.upsert`: Store embeddings
- `vector.query`: Semantic search over stored content

### Visualization Tools
- `viz.plot`: Generate charts (PNG/SVG) from tabular data
- `viz.create_diagram`: Create diagrams from specifications

### Delivery Tools
- `mail.send`: Send emails
- `calendar.create_event`: Create calendar events
- `docs.export`: Export to Google Docs/Notion

### Policy Tools
- `policy.check`: P0 safety & compliance guard

## 🚀 Quick Start

### 🆓 FREE Setup (Recommended - Zero Cost!)

```bash
# Install FREE dependencies
pip install -r requirements-free.txt

# Install Ollama (local, unlimited, free)
# Download from: https://ollama.ai/
ollama pull llama3.2

# Configure for free usage
cp .env.free .env
# Edit: USE_OLLAMA=true

# Run a demo - 100% FREE!
python demos/policy_brief_demo.py
```

**💰 Total Cost: $0 | See [FREE_SETUP_GUIDE.md](FREE_SETUP_GUIDE.md) for details**

### 💳 Paid Setup (OpenAI)

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run a demo
python demos/policy_brief_demo.py
```

## 📋 Demo Scenarios

### 1. Policy Brief Generator
```python
result = await hub.execute(
    goal="Draft a 2-page brief on India's EV battery policies; "
         "include a chart from the latest PDF on the Ministry site "
         "and email it to my team."
)
```

### 2. Data Memo Creator
```python
result = await hub.execute(
    goal="From this CSV, create 2 charts + a one-pager, "
         "email it to myself."
)
```

### 3. Literature Review
```python
result = await hub.execute(
    goal="Compare 4 papers on transformer architectures, "
         "produce a matrix (method, dataset, metrics), "
         "highlight contradictions."
)
```

## 📊 Evaluation Metrics

### Task Success Rate
- % of runs that produce requested artifact without manual intervention
- Target: >85%

### Factuality Score
- Citation coverage: % of claims with valid citations
- Source consistency: Cross-validation across sources
- Target: >90%

### Tool Efficiency
- Average tool calls per task
- Retry rate per tool
- Mean latency per phase

### Usability (5-point rubric)
- Clarity of output
- Completeness of analysis
- Formatting quality
- Traceability of sources

## 🔮 Stretch Goals

- [ ] Parallel subtask execution with dependency graph resolution
- [ ] Cost/latency budgeter for automatic model selection
- [ ] PII/secret detection via `policy.check` before export
- [ ] Fine-tuned verifier mini-model for numeric cross-checks
- [ ] Interactive clarification dialogs during execution
- [ ] Multi-turn refinement based on user feedback

## 📁 Project Structure

```
agentic-research-hub/
├── README.md
├── requirements.txt
├── .env.example
├── src/
│   ├── __init__.py
│   ├── hub.py                 # Main orchestrator
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── controller.py      # Planner/arbiter
│   │   ├── analyst.py         # Synthesis & drafting
│   │   ├── verifier.py        # Fact-checking
│   │   ├── formatter.py       # Output formatting
│   │   └── executor.py        # Tool execution
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── tool_registry.py   # Tool definitions
│   │   ├── tool_executor.py   # Execution wrapper
│   │   └── schemas/           # JSON schemas for tools
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── scratchpad.py      # Short-term memory
│   │   ├── vector_store.py    # Long-term RAG
│   │   └── provenance.py      # Audit logging
│   └── utils/
│       ├── __init__.py
│       ├── prompts.py         # Agent prompts
│       └── evaluation.py      # Metrics & scoring
├── demos/
│   ├── policy_brief_demo.py
│   ├── data_memo_demo.py
│   └── lit_review_demo.py
└── tests/
    ├── test_agents.py
    ├── test_tools.py
    └── test_integration.py
```

## 🔧 Configuration

The system uses environment variables and a configuration file:

```python
# .env
OPENAI_API_KEY=your_key_here
MCP_WEB_ENDPOINT=http://localhost:8080
MCP_VECTOR_ENDPOINT=http://localhost:8081
# ... other MCP endpoints
```

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

## 📄 License

MIT License - see LICENSE file for details
