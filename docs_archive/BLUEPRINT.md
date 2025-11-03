# Agentic Research & Execution Hub - Technical Blueprint

## 1. System Overview

The Agentic Research & Execution Hub is a multi-agent system designed to autonomously research, synthesize, and deliver information products. It combines planning, execution, verification, and delivery in a cohesive workflow with full auditability.

## 2. Agent Architecture

### 2.1 Controller Agent (Planner/Arbiter)

**Responsibilities:**
- Parse user goals into structured execution plans
- Decompose complex requests into atomic subtasks
- Route subtasks to specialist agents
- Manage dependencies between subtasks
- Monitor progress and trigger retries on failures

**Key Methods:**
```python
async def plan(user_goal: str) -> ExecutionPlan
async def route_task(task: Task) -> Agent
async def monitor_execution() -> ExecutionStatus
async def handle_failure(task: Task, error: Error) -> RetryStrategy
```

**Decision Logic:**
- Uses few-shot prompting with task decomposition examples
- Maintains a task dependency graph (DAG)
- Implements priority-based scheduling
- Tracks resource budgets (cost, time, API calls)

### 2.2 Analyst Agent

**Responsibilities:**
- Synthesize findings from multiple sources
- Write drafts (reports, briefs, summaries)
- Request additional evidence when confidence is low
- Generate structured outputs (tables, lists, comparisons)

**Key Methods:**
```python
async def synthesize(sources: List[Source]) -> Synthesis
async def draft_document(synthesis: Synthesis, template: str) -> Document
async def assess_confidence() -> ConfidenceScore
async def identify_gaps() -> List[InformationGap]
```

**Capabilities:**
- Multi-document comparison and contrast
- Claim extraction and structuring
- Gap analysis (missing data, contradictions)
- Template-based generation (policy brief, memo, review)

### 2.3 Verifier Agent

**Responsibilities:**
- Cross-check factual claims against sources
- Detect contradictions and inconsistencies
- Compute confidence scores for statements
- Flag missing or weak citations

**Key Methods:**
```python
async def verify_claims(claims: List[Claim], sources: List[Source]) -> List[Verification]
async def detect_contradictions(sources: List[Source]) -> List[Contradiction]
async def compute_confidence(claim: Claim) -> float
async def check_citations(document: Document) -> CitationReport
```

**Verification Strategies:**
- Exact match: Direct quotes from sources
- Semantic similarity: Embeddings-based comparison
- Entailment: LLM-based logical verification
- Numeric validation: Cross-check numbers against tables/charts

### 2.4 Formatter Agent

**Responsibilities:**
- Transform structured data into final artifacts
- Insert figures, charts, and tables
- Apply formatting standards (Markdown, HTML, PDF)
- Generate citations and references

**Key Methods:**
```python
async def format_document(content: Content, style: Style) -> Document
async def insert_figures(doc: Document, figures: List[Figure]) -> Document
async def generate_citations(sources: List[Source], style: CitationStyle) -> str
async def export(document: Document, format: ExportFormat) -> bytes
```

**Output Formats:**
- Markdown with embedded images
- HTML with CSS styling
- PDF via LaTeX or HTML-to-PDF
- Google Docs API
- Notion API

### 2.5 Executor Agent

**Responsibilities:**
- Execute tool calls to MCP services
- Handle retries and error recovery
- Cache results for efficiency
- Track tool usage metrics

**Key Methods:**
```python
async def call_tool(tool_name: str, params: dict) -> ToolResult
async def retry_on_failure(tool_call: ToolCall) -> ToolResult
async def cache_result(tool_call: ToolCall, result: ToolResult)
async def get_cached_result(tool_call: ToolCall) -> Optional[ToolResult]
```

## 3. MCP Tool Integration Layer

### 3.1 Tool Registry

Central registry of all available MCP tools with JSON schemas:

```python
TOOL_REGISTRY = {
    "web.search": {
        "description": "Search the web and return top results",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "recency_days": {"type": "integer", "minimum": 0},
                "max_results": {"type": "integer", "default": 10}
            },
            "required": ["query"]
        },
        "output_schema": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "url": {"type": "string"},
                    "snippet": {"type": "string"},
                    "date": {"type": "string"}
                }
            }
        }
    },
    # ... additional tools
}
```

### 3.2 Tool Execution Wrapper

Standardizes tool calls with logging, error handling, and caching:

```python
class ToolExecutor:
    async def execute(self, tool_name: str, params: dict) -> ToolResult:
        # 1. Validate params against schema
        # 2. Check cache
        # 3. Execute with timeout
        # 4. Log to provenance store
        # 5. Handle errors with retries
        # 6. Cache result
        # 7. Return standardized result
```

### 3.3 Tool Categories

**Web Tools:**
- `web.search`: Brave/Google Search API
- `web.open`: Playwright-based scraping
- `web.extract_table`: Beautiful Soup + pandas

**File Tools:**
- `files.read`: Local file reading
- `files.write`: Local file writing
- `files.convert_pdf_to_images`: PyMuPDF

**Vector/RAG Tools:**
- `vector.upsert`: Pinecone/Weaviate/Chroma
- `vector.query`: Semantic search with filters

**Visualization Tools:**
- `viz.plot`: Matplotlib/Plotly
- `viz.create_diagram`: Graphviz/Mermaid

**Delivery Tools:**
- `mail.send`: SMTP/SendGrid
- `calendar.create_event`: Google Calendar API
- `docs.export`: Google Docs/Notion API

**Policy Tools:**
- `policy.check`: PII detection, content safety

## 4. Data & Memory Systems

### 4.1 Short-term Scratchpad

In-memory store for active session:

```python
class Scratchpad:
    def __init__(self):
        self.plan: ExecutionPlan = None
        self.intermediate_results: Dict[str, Any] = {}
        self.notes: List[str] = []
        self.context: Dict[str, Any] = {}
    
    def add_note(self, note: str)
    def store_result(self, task_id: str, result: Any)
    def get_result(self, task_id: str) -> Any
    def update_context(self, key: str, value: Any)
```

### 4.2 Long-term Vector DB

Persistent storage for reusable knowledge:

```python
class VectorStore:
    async def upsert_document(self, doc: Document, metadata: dict)
    async def query(self, query: str, filters: dict, top_k: int) -> List[Document]
    async def store_verified_snippet(self, snippet: str, source: Source, confidence: float)
    async def retrieve_user_preferences() -> dict
```

**Stored Items:**
- Verified snippets from past research
- User preferences and templates
- Reusable prompts and examples
- Cached web content

### 4.3 Provenance Store

Immutable log of all operations:

```python
class ProvenanceStore:
    async def log_tool_call(self, call: ToolCall, result: ToolResult)
    async def log_agent_decision(self, agent: str, decision: Decision)
    async def get_execution_trace(self, session_id: str) -> List[LogEntry]
    async def export_audit_trail(self, session_id: str) -> str
```

**Log Format (JSONL):**
```json
{
  "timestamp": "2025-10-28T09:15:00Z",
  "session_id": "abc123",
  "agent": "executor",
  "tool_name": "web.search",
  "params": {"query": "India EV battery policy 2024", "recency_days": 90},
  "result": {"status": "success", "results": [...]},
  "latency_ms": 342
}
```

## 5. Workflow Example: Policy Brief

### User Request
"Draft me a 2-page brief on India's EV battery policies; include a chart from the latest PDF on the Ministry site and email it to my team."

### Execution Flow

**Step 1: Planning (Controller)**
```python
plan = {
    "goal": "Draft 2-page EV battery policy brief with chart",
    "subtasks": [
        {"id": "t1", "type": "search", "desc": "Find recent India EV battery policy docs"},
        {"id": "t2", "type": "retrieve", "desc": "Download Ministry PDF", "depends_on": ["t1"]},
        {"id": "t3", "type": "extract", "desc": "Extract table/data for chart", "depends_on": ["t2"]},
        {"id": "t4", "type": "analyze", "desc": "Synthesize policy findings", "depends_on": ["t1", "t2"]},
        {"id": "t5", "type": "visualize", "desc": "Create chart", "depends_on": ["t3"]},
        {"id": "t6", "type": "format", "desc": "Generate 2-page brief", "depends_on": ["t4", "t5"]},
        {"id": "t7", "type": "verify", "desc": "Fact-check and cite", "depends_on": ["t6"]},
        {"id": "t8", "type": "deliver", "desc": "Email to team", "depends_on": ["t7"]}
    ]
}
```

**Step 2: Execution (Executor + Analyst)**
- `t1`: Call `web.search("India EV battery policy 2024 Ministry", recency_days=180)`
- `t2`: Call `web.open(ministry_pdf_url)` + `files.convert_pdf_to_images()`
- `t3`: Call `web.extract_table(pdf_page_3)`
- `t4`: Analyst synthesizes findings from search results and PDF
- `t5`: Call `viz.plot(data=extracted_table, chart_type="bar")`

**Step 3: Verification (Verifier)**
- Cross-check policy dates against official sources
- Verify numeric data from table
- Compute confidence score for each claim

**Step 4: Formatting (Formatter)**
- Apply 2-page brief template
- Insert chart image
- Generate citations in APA format
- Export to PDF

**Step 5: Delivery (Executor)**
- Call `mail.send(to="team@company.com", subject="...", body="...", attachments=[brief.pdf])`

**Step 6: Provenance Logging**
- Record all tool calls, decisions, and outputs
- Generate audit trail with citations

## 6. Evaluation Framework

### 6.1 Metrics Collection

```python
class EvaluationMetrics:
    def __init__(self):
        self.task_success_count = 0
        self.task_failure_count = 0
        self.tool_calls: List[ToolCallMetric] = []
        self.factuality_scores: List[float] = []
        self.usability_scores: List[UsabilityScore] = []
    
    def record_task_outcome(self, success: bool)
    def record_tool_call(self, tool: str, latency: float, retries: int)
    def record_factuality(self, score: float, citation_coverage: float)
    def record_usability(self, clarity: int, completeness: int, formatting: int, traceability: int)
    
    def compute_summary(self) -> MetricsSummary
```

### 6.2 Task Success Evaluation

**Criteria:**
- Artifact produced (doc, email, chart)
- No manual intervention required
- Completed within timeout
- No critical errors

**Scoring:**
```python
def evaluate_task_success(execution: Execution) -> bool:
    return (
        execution.artifact_exists() and
        not execution.required_manual_intervention() and
        execution.completed_within_timeout() and
        not execution.has_critical_errors()
    )
```

### 6.3 Factuality Evaluation

**LLM-as-Judge:**
```python
async def evaluate_factuality(claim: str, sources: List[Source]) -> FactualityScore:
    prompt = f"""
    Evaluate if this claim is supported by the provided sources.
    
    Claim: {claim}
    
    Sources:
    {format_sources(sources)}
    
    Rate on a scale of 0-1:
    - 0: Contradicted by sources
    - 0.5: Not mentioned in sources
    - 1: Fully supported by sources
    
    Return JSON: {{"score": float, "reasoning": str, "supporting_quote": str}}
    """
    response = await llm.complete(prompt)
    return parse_factuality_score(response)
```

**Citation Coverage:**
```python
def compute_citation_coverage(document: Document) -> float:
    claims = extract_claims(document)
    cited_claims = [c for c in claims if c.has_citation]
    return len(cited_claims) / len(claims)
```

### 6.4 Tool Efficiency Metrics

```python
class ToolEfficiencyMetrics:
    avg_calls_per_task: float
    retry_rate_per_tool: Dict[str, float]
    mean_latency_per_phase: Dict[str, float]
    cache_hit_rate: float
```

### 6.5 Usability Scoring (5-point rubric)

```python
@dataclass
class UsabilityScore:
    clarity: int  # 1-5: Is the output easy to understand?
    completeness: int  # 1-5: Does it address all parts of the request?
    formatting: int  # 1-5: Is it well-formatted and professional?
    traceability: int  # 1-5: Can you trace claims back to sources?
    
    def overall(self) -> float:
        return (self.clarity + self.completeness + self.formatting + self.traceability) / 4
```

## 7. Stretch Goals Implementation

### 7.1 Parallel Subtask Execution

**Dependency Graph Resolution:**
```python
class DependencyGraph:
    def __init__(self, tasks: List[Task]):
        self.graph = self._build_graph(tasks)
    
    def get_executable_tasks(self, completed: Set[str]) -> List[Task]:
        """Return tasks whose dependencies are all completed"""
        return [t for t in self.graph.nodes if self._can_execute(t, completed)]
    
    async def execute_parallel(self) -> Dict[str, Any]:
        completed = set()
        results = {}
        
        while len(completed) < len(self.graph.nodes):
            executable = self.get_executable_tasks(completed)
            batch_results = await asyncio.gather(
                *[self.execute_task(t) for t in executable]
            )
            for task, result in zip(executable, batch_results):
                results[task.id] = result
                completed.add(task.id)
        
        return results
```

### 7.2 Cost/Latency Budgeter

```python
class ModelSelector:
    def select_model(self, task: Task, budget: Budget) -> Model:
        if task.complexity == "low" and budget.cost_remaining < 0.01:
            return Model.GPT_3_5_TURBO
        elif task.requires_reasoning:
            return Model.GPT_4
        elif task.type == "summarization":
            return Model.CLAUDE_HAIKU
        else:
            return Model.GPT_4_TURBO
```

### 7.3 PII/Secret Detection

```python
async def check_policy_compliance(content: str) -> ComplianceReport:
    result = await mcp_tools.call("policy.check", {
        "content": content,
        "checks": ["pii", "secrets", "profanity", "safety"]
    })
    
    if result.has_violations():
        return ComplianceReport(
            passed=False,
            violations=result.violations,
            redacted_content=result.redacted_content
        )
    
    return ComplianceReport(passed=True)
```

### 7.4 Fine-tuned Verifier Model

**Training Data Format:**
```json
{
  "claim": "India's EV battery capacity reached 50 GWh in 2024",
  "source": "According to the Ministry report, installed capacity was 50 GWh by December 2024.",
  "label": "supported",
  "confidence": 1.0
}
```

**Model Architecture:**
- Base: RoBERTa or DeBERTa
- Task: Natural Language Inference (NLI)
- Output: {supported, neutral, contradicted}

## 8. Implementation Checklist

### Phase 1: Core Infrastructure (Week 1-2)
- [ ] Set up project structure
- [ ] Implement agent base classes
- [ ] Build MCP tool integration layer
- [ ] Create scratchpad and basic logging

### Phase 2: Agent Implementation (Week 3-4)
- [ ] Implement Controller agent with planning
- [ ] Implement Analyst agent with synthesis
- [ ] Implement Executor agent with tool calls
- [ ] Implement basic Verifier agent

### Phase 3: Memory & Provenance (Week 5)
- [ ] Set up vector database integration
- [ ] Implement provenance logging
- [ ] Build replay functionality

### Phase 4: Formatting & Delivery (Week 6)
- [ ] Implement Formatter agent
- [ ] Add export formats (Markdown, PDF, HTML)
- [ ] Integrate email and calendar APIs

### Phase 5: Demo Scenarios (Week 7)
- [ ] Build policy brief demo
- [ ] Build data memo demo
- [ ] Build lit review demo

### Phase 6: Evaluation (Week 8)
- [ ] Implement metrics collection
- [ ] Build evaluation framework
- [ ] Run benchmarks on demos

### Phase 7: Stretch Goals (Week 9-10)
- [ ] Add parallel execution
- [ ] Implement cost budgeter
- [ ] Add PII detection
- [ ] Fine-tune verifier model (optional)

## 9. Technology Stack

**Core:**
- Python 3.11+
- AsyncIO for concurrency
- Pydantic for data validation

**LLM/AI:**
- OpenAI API (GPT-4, GPT-3.5)
- Anthropic API (Claude)
- LangChain for orchestration
- Instructor for structured outputs

**Vector Store:**
- Pinecone / Weaviate / ChromaDB

**Web Tools:**
- httpx for HTTP requests
- Playwright for scraping
- Beautiful Soup for parsing

**Visualization:**
- Matplotlib / Plotly
- Graphviz for diagrams

**Document Processing:**
- PyMuPDF for PDFs
- python-docx for Word
- markdown2 for Markdown

**Delivery:**
- SendGrid / SMTP for email
- Google APIs for Docs/Calendar
- Notion API

**Testing:**
- pytest
- pytest-asyncio
- pytest-mock

## 10. Success Criteria

### Minimum Viable Product (MVP)
- Successfully executes all 3 demo scenarios
- Task success rate >70%
- Citation coverage >80%
- Average latency <2 minutes per task

### Production-Ready
- Task success rate >85%
- Citation coverage >90%
- Average latency <1 minute per task
- Usability score >4.0/5.0
- Full audit trail for all executions
- Comprehensive error handling
- API rate limiting and retry logic

### Advanced Features
- Parallel execution reduces latency by 30%
- Cost optimization reduces API costs by 40%
- PII detection catches all test cases
- Verifier model accuracy >92% on NLI task
