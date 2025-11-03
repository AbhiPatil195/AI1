# Quick Start Guide

Get the Agentic Research & Execution Hub running in 5 minutes.

## Prerequisites

- Python 3.11+
- OpenAI API key

## Installation

### 1. Clone and Setup

```bash
# Clone repository
git clone <your-repo-url>
cd agentic-research-hub

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit .env and add your API key
notepad .env  # Windows
nano .env     # Linux/Mac
```

Minimum required in `.env`:
```ini
OPENAI_API_KEY=sk-your-key-here
```

### 3. Run Your First Demo

```bash
python demos/policy_brief_demo.py
```

## Basic Usage

### Simple Example

```python
import asyncio
from src.hub import ResearchHub

async def main():
    # Initialize hub
    hub = ResearchHub()
    
    # Define your goal
    goal = "Search for recent AI papers and create a summary"
    
    # Execute
    result = await hub.execute(goal=goal)
    
    # Check results
    if result.success:
        print(f"✓ Success!")
        print(f"Artifact: {result.artifact.content[:200]}...")
        print(f"Time: {result.execution_time_seconds:.2f}s")
    else:
        print(f"✗ Failed: {result.error}")

if __name__ == "__main__":
    asyncio.run(main())
```

### With Context and Budget

```python
result = await hub.execute(
    goal="Analyze quarterly sales and create charts",
    context={
        "data_file": "./data/sales.csv",
        "output_format": "PDF"
    },
    budget={
        "cost_usd": 5.0,
        "time_seconds": 120
    }
)
```

## Available Demos

### 1. Policy Brief
Research a topic and create a formatted brief:
```bash
python demos/policy_brief_demo.py
```

### 2. Data Memo
Analyze data and create visualizations:
```bash
python demos/data_memo_demo.py
```

### 3. Literature Review
Compare papers and create comparison matrix:
```bash
python demos/lit_review_demo.py
```

## Common Goals

### Research & Summarize
```python
"Search for information on quantum computing breakthroughs in 2024 
and create a 1-page summary with key findings"
```

### Data Analysis
```python
"From sales_data.csv, create a bar chart of revenue by region 
and a trend line for the past 12 months"
```

### Document Generation
```python
"Draft a 2-page project proposal for an AI chatbot, 
include technical architecture and timeline"
```

### Multi-source Research
```python
"Compare Python vs JavaScript for backend development,
create a pros/cons table, cite sources"
```

## Understanding Results

### ExecutionResult Object

```python
result = await hub.execute(goal)

# Core attributes
result.success          # bool: Did it succeed?
result.artifact         # Artifact: The generated output
result.artifact_type    # str: "document", "email", "chart", etc.
result.session_id       # str: Unique session identifier
result.execution_time_seconds  # float: How long it took
result.provenance_log   # List[Dict]: Full audit trail
result.metrics          # Dict: Performance metrics
result.error           # str: Error message if failed
```

### Accessing the Artifact

```python
if result.success:
    artifact = result.artifact
    
    print(f"Type: {artifact.type}")
    print(f"Format: {artifact.format}")
    print(f"Content:\n{artifact.content}")
    print(f"Metadata: {artifact.metadata}")
```

### Viewing Metrics

```python
metrics = result.metrics

print(f"Task Success Rate: {metrics['task_success_rate']:.1%}")
print(f"Tool Calls: {metrics['avg_tool_calls_per_task']:.1f}")
print(f"Latency: {metrics['avg_latency_ms']:.0f}ms")
print(f"Cache Hit Rate: {metrics['cache_hit_rate']:.1%}")
print(f"Factuality: {metrics['avg_factuality_score']:.2f}")
```

### Audit Trail

```python
# Get human-readable audit trail
audit = await hub.get_audit_trail(result.session_id)
print(audit)

# Or examine log entries
for entry in result.provenance_log:
    print(f"{entry['timestamp']}: {entry['type']}")
    if entry['type'] == 'tool_call':
        print(f"  Tool: {entry['tool_name']}")
        print(f"  Success: {entry['success']}")
```

## Configuration Options

### Model Selection

```python
from src.hub import ResearchHub

hub = ResearchHub(config={
    "default_model": "gpt-4-turbo-preview",  # or "gpt-3.5-turbo"
    "temperature": 0.7
})
```

### Cache Settings

```python
hub = ResearchHub(config={
    "cache_enabled": True,
    "cache_ttl_seconds": 3600
})
```

### Resource Budgets

```python
result = await hub.execute(
    goal="...",
    budget={
        "cost_usd": 10.0,          # Max cost
        "time_seconds": 300,       # Max time
        "max_tool_calls": 50       # Max API calls
    }
)
```

## Troubleshooting

### "No module named 'src'"
Make sure you're running from the project root:
```bash
cd agentic-research-hub
python demos/policy_brief_demo.py
```

### "OpenAI API key not found"
Check your `.env` file:
```bash
# Should contain:
OPENAI_API_KEY=sk-...
```

### Tests failing
Install test dependencies:
```bash
pip install pytest pytest-asyncio pytest-cov
pytest
```

### Import errors
Reinstall dependencies:
```bash
pip install -r requirements.txt --force-reinstall
```

## Next Steps

1. **Explore Architecture**: Read `ARCHITECTURE.md` for system design
2. **Read Blueprint**: See `BLUEPRINT.md` for technical details  
3. **Run Tests**: `pytest` to verify installation
4. **Try Custom Goals**: Modify demos with your own goals
5. **Add MCP Tools**: Extend with custom tool integrations

## Getting Help

- **Documentation**: See `README.md`, `BLUEPRINT.md`, `ARCHITECTURE.md`
- **Examples**: Check `demos/` directory
- **Tests**: Review `tests/` for usage patterns
- **Issues**: Open an issue on GitHub

## Example Output

```
================================================================================
DEMO: Policy Brief Generation
================================================================================

Goal: Draft me a 2-page brief on India's EV battery policies...

[INFO] Planning for goal...
[INFO] Generated plan with 8 subtasks
[INFO] Executing Phase 1: Search & Retrieve
[INFO] Executing Phase 2: Analysis
[INFO] Executing Phase 3: Verification
[INFO] Executing Phase 4: Formatting

================================================================================
EXECUTION RESULTS
================================================================================
Success: True
Session ID: session_abc123def456
Execution Time: 45.32 seconds
Artifact Type: document

--- ARTIFACT PREVIEW ---
# India EV Battery Policy Brief

## Executive Summary
India's electric vehicle battery policies have evolved significantly...

--- METRICS ---
task_success_rate: 1.00
avg_tool_calls_per_task: 6.50
avg_factuality_score: 0.87
avg_citation_coverage: 0.92

================================================================================
DEMO COMPLETED SUCCESSFULLY
================================================================================
```

Happy researching! 🚀
