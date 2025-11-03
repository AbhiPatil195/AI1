# Contributing to Agentic Research & Execution Hub

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

### Prerequisites
- Python 3.11 or higher
- Git
- OpenAI API key (for LLM integration)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd agentic-research-hub
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

5. Run tests:
```bash
pytest
```

## Project Structure

```
src/
├── agents/          # Agent implementations
├── mcp/             # MCP tool integration
├── memory/          # Memory systems
├── utils/           # Utilities
└── hub.py           # Main orchestrator

demos/               # Demo scenarios
tests/               # Test suite
```

## Code Style

- Follow PEP 8
- Use type hints
- Add docstrings for all public functions
- Keep functions focused and single-purpose
- Maximum line length: 100 characters

### Example:
```python
async def execute_task(self, task: Task) -> Dict[str, Any]:
    """
    Execute a single task.
    
    Args:
        task: Task object with id, type, and parameters
        
    Returns:
        Dictionary with task results
        
    Raises:
        TaskExecutionError: If task fails after retries
    """
    pass
```

## Testing

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_agents.py

# With coverage
pytest --cov=src --cov-report=html

# Unit tests only
pytest -m unit

# Skip slow tests
pytest -m "not slow"
```

### Writing Tests

- Place tests in `tests/` directory
- Name test files `test_*.py`
- Use descriptive test names
- Include docstrings
- Use fixtures for common setup

```python
@pytest.mark.asyncio
async def test_controller_creates_valid_plan(scratchpad, provenance):
    """Test that controller agent creates valid execution plans"""
    controller = ControllerAgent(scratchpad, provenance)
    plan = await controller.plan("Test goal")
    assert isinstance(plan, ExecutionPlan)
    assert len(plan.subtasks) > 0
```

## Adding New Agents

1. Create new file in `src/agents/`
2. Inherit from `BaseAgent`
3. Implement required methods
4. Add to `src/agents/__init__.py`
5. Write tests in `tests/test_agents.py`
6. Update documentation

Example:
```python
from src.agents.base import BaseAgent

class NewAgent(BaseAgent):
    """Description of what this agent does"""
    
    async def execute(self, *args, **kwargs):
        """Main execution method"""
        pass
```

## Adding New MCP Tools

1. Add tool definition to `src/mcp/tool_registry.py`:
```python
"tool.name": {
    "description": "What the tool does",
    "input_schema": {
        "type": "object",
        "properties": {
            "param": {"type": "string"}
        },
        "required": ["param"]
    }
}
```

2. Implement tool logic in `src/mcp/tool_executor.py`
3. Add tests
4. Update documentation

## Pull Request Process

1. **Fork the repository**

2. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes:**
   - Write code
   - Add tests
   - Update documentation

4. **Run tests and linting:**
   ```bash
   pytest
   black src/ tests/
   mypy src/
   ```

5. **Commit with clear messages:**
   ```bash
   git commit -m "Add: Brief description of changes"
   ```

6. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Open a Pull Request:**
   - Describe what changed and why
   - Reference any related issues
   - Ensure all tests pass

## Commit Message Guidelines

Format: `Type: Brief description`

Types:
- `Add:` New feature
- `Fix:` Bug fix
- `Refactor:` Code restructuring
- `Docs:` Documentation
- `Test:` Test additions/changes
- `Chore:` Maintenance tasks

Examples:
- `Add: Parallel execution support for tasks`
- `Fix: Cache key generation for tool calls`
- `Docs: Update architecture diagrams`

## Documentation

- Update README.md for user-facing changes
- Update BLUEPRINT.md for architectural changes
- Update ARCHITECTURE.md for system design changes
- Add inline code comments for complex logic
- Update demo scripts if APIs change

## Code Review

All submissions require review. Reviewers will check:
- Code quality and style
- Test coverage
- Documentation completeness
- Performance implications
- Security considerations

## Reporting Issues

When reporting bugs, include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Error messages and stack traces

## Feature Requests

For new features:
- Describe the use case
- Explain why it's valuable
- Suggest implementation approach
- Consider backward compatibility

## Questions?

- Open an issue for general questions
- Tag with `question` label
- Check existing issues first

## License

By contributing, you agree that your contributions will be licensed under the project's MIT License.

---

Thank you for contributing to the Agentic Research & Execution Hub! 🚀
