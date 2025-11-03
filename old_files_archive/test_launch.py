"""Quick test to verify the system is working"""

import sys
from pathlib import Path

# Test imports
try:
    from src.agents.controller import ControllerAgent
    from src.agents.analyst import AnalystAgent
    from src.agents.verifier import VerifierAgent
    from src.agents.formatter import FormatterAgent
    from src.agents.executor import ExecutorAgent
    from src.memory.scratchpad import Scratchpad
    from src.memory.provenance import ProvenanceStore
    from src.mcp.tool_registry import list_tools, TOOL_REGISTRY
    from src.utils.evaluation import EvaluationMetrics
    
    print("✅ All imports successful!")
    print(f"\n📦 Available Components:")
    print(f"   - 5 Agents: Controller, Analyst, Verifier, Formatter, Executor")
    print(f"   - 3 Memory Systems: Scratchpad, VectorStore, ProvenanceStore")
    print(f"   - {len(list_tools())} MCP Tools registered")
    print(f"   - Evaluation metrics framework")
    
    # Test agent initialization
    scratchpad = Scratchpad()
    provenance = ProvenanceStore()
    
    print(f"\n✅ Memory systems initialized")
    print(f"   - Scratchpad: {scratchpad.summary()}")
    
    # List available tools
    print(f"\n🛠️  Available MCP Tools:")
    for i, tool in enumerate(list_tools()[:10], 1):
        schema = TOOL_REGISTRY[tool]
        print(f"   {i}. {tool} - {schema['description'][:60]}...")
    
    if len(list_tools()) > 10:
        print(f"   ... and {len(list_tools()) - 10} more tools")
    
    print(f"\n🚀 System is ready to launch!")
    print(f"\n📝 Next steps:")
    print(f"   1. Add your OPENAI_API_KEY to .env file")
    print(f"   2. Run: python demos/policy_brief_demo.py")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print(f"\nSome dependencies may be missing. Try:")
    print(f"   pip install openai anthropic langchain pydantic loguru")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
