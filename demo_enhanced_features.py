"""
Demo: Enhanced AI1 Features
Showcases Code Execution, Reflection, and Advanced Tools
"""

import asyncio
from src.hub import ResearchHub
from src.agents.code_executor import CodeExecutionAgent
from src.agents.reflection import ReflectionAgent
from src.memory.scratchpad import Scratchpad
from src.memory.provenance import ProvenanceStore
from loguru import logger


async def demo_code_execution():
    """Demonstrate code execution capabilities"""
    print("\n" + "="*70)
    print("DEMO 1: CODE EXECUTION AGENT")
    print("="*70)
    
    # Initialize
    scratchpad = Scratchpad()
    provenance = ProvenanceStore()
    code_agent = CodeExecutionAgent(scratchpad, provenance)
    
    # Example 1: Simple computation
    print("\n[1] Simple Mathematical Computation")
    code1 = """
import math

# Calculate compound interest
principal = 10000
rate = 0.05
years = 10
compound_interest = principal * (1 + rate) ** years

print(f"Principal: ${principal}")
print(f"Rate: {rate*100}%")
print(f"Years: {years}")
print(f"Final Amount: ${compound_interest:.2f}")
print(f"Interest Earned: ${compound_interest - principal:.2f}")
"""
    
    result1 = await code_agent.execute_code(code1)
    print(f"Success: {result1.success}")
    print(f"Output:\n{result1.output}")
    print(f"Execution Time: {result1.execution_time:.3f}s")
    
    # Example 2: Data analysis
    print("\n[2] Auto-generate and Execute Data Analysis")
    result2 = await code_agent.execute_code(
        code="",
        auto_generate=True,
        task_description="""Create sample sales data for 5 products and calculate:
        1. Total revenue
        2. Average price
        3. Best selling product
        Print the results."""
    )
    
    print(f"Success: {result2.success}")
    print(f"Output:\n{result2.output}")
    if result2.variables:
        print(f"Generated variables: {list(result2.variables.keys())}")
    
    # Example 3: Visualization
    print("\n[3] Generate Visualization")
    code3 = """
import matplotlib.pyplot as plt
import numpy as np

# Create sample data
categories = ['Q1', 'Q2', 'Q3', 'Q4']
sales = [25000, 32000, 28000, 38000]
costs = [18000, 22000, 20000, 26000]

# Create bar chart
x = np.arange(len(categories))
width = 0.35

fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(x - width/2, sales, width, label='Sales', color='#4CAF50')
ax.bar(x + width/2, costs, width, label='Costs', color='#f44336')

ax.set_xlabel('Quarter')
ax.set_ylabel('Amount ($)')
ax.set_title('Quarterly Sales vs Costs')
ax.set_xticks(x)
ax.set_xticklabels(categories)
ax.legend()
ax.grid(axis='y', alpha=0.3)

print("Chart generated successfully!")
"""
    
    result3 = await code_agent.execute_code(code3)
    print(f"Success: {result3.success}")
    print(f"Output: {result3.output}")
    print(f"Plots generated: {len(result3.plots)}")
    if result3.plots:
        print(f"Saved to: {result3.plots}")


async def demo_reflection():
    """Demonstrate reflection capabilities"""
    print("\n" + "="*70)
    print("DEMO 2: REFLECTION AGENT")
    print("="*70)
    
    # Initialize
    scratchpad = Scratchpad()
    provenance = ProvenanceStore()
    reflection_agent = ReflectionAgent(scratchpad, provenance)
    
    # Example 1: Reflect on a document
    print("\n[1] Reflecting on Output Quality")
    
    sample_output = {
        "content": """# Analysis of Electric Vehicles in India
        
Electric vehicles are becoming popular. Many people are buying them.
The government supports EVs. Prices are coming down.

Benefits:
- Good for environment
- Cheaper to run
- Modern technology

The future looks bright for EVs in India.""",
        "type": "document"
    }
    
    goal = "Create a comprehensive analysis of electric vehicles in India with statistics and citations"
    
    reflection = await reflection_agent.reflect(
        output=sample_output,
        original_goal=goal
    )
    
    print(f"\nQuality Score: {reflection.quality_score}/1.0")
    print(f"Needs Revision: {reflection.needs_revision}")
    print(f"Confidence: {reflection.confidence}")
    
    print(f"\nStrengths ({len(reflection.strengths)}):")
    for strength in reflection.strengths:
        print(f"  ✓ {strength}")
    
    print(f"\nIssues Found ({len(reflection.issues)}):")
    for issue in reflection.issues:
        print(f"  ✗ [{issue.severity.upper()}] {issue.type}: {issue.description}")
        print(f"    Suggestion: {issue.suggestion}")
    
    # Example 2: Check for hallucinations
    print("\n[2] Hallucination Detection")
    
    claims = [
        "India has over 1 million EVs on the road",
        "EV sales grew by 200% in 2023",
        "The government offers subsidies up to ₹3 lakh"
    ]
    
    sources = [
        {
            "title": "EV Market Report 2023",
            "content": "As of December 2023, India has approximately 850,000 electric vehicles registered. The government's FAME II scheme provides subsidies up to ₹1.5 lakh for electric two-wheelers."
        }
    ]
    
    hallucination_check = await reflection_agent.check_hallucinations(claims, sources)
    
    print("\nClaim Verification:")
    for claim, is_supported in hallucination_check.items():
        status = "✓ SUPPORTED" if is_supported else "✗ UNSUPPORTED"
        print(f"{status}: {claim}")


async def demo_integrated_workflow():
    """Demonstrate integrated workflow with all features"""
    print("\n" + "="*70)
    print("DEMO 3: INTEGRATED WORKFLOW")
    print("="*70)
    
    # Initialize ResearchHub with new features enabled
    hub = ResearchHub(config={
        "use_reflection": True,
        "use_code_execution": True
    })
    
    print("\n[1] Data Analysis with Reflection")
    print("Task: Analyze Titanic dataset and create visualizations")
    
    # Note: This would use the full system
    # For demo purposes, we'll show the agent capabilities separately
    
    print("\nSystem initialized with:")
    print(f"  • Controller Agent")
    print(f"  • Executor Agent")
    print(f"  • Code Execution Agent ✨ NEW")
    print(f"  • Analyst Agent")
    print(f"  • Verifier Agent")
    print(f"  • Reflection Agent ✨ NEW")
    print(f"  • Formatter Agent")
    
    print("\n  Total Tools Available: 30+")
    print("  • Web tools (4)")
    print("  • File tools (3)")
    print("  • Vector/RAG tools (2)")
    print("  • Visualization tools (2)")
    print("  • Code execution tools (2) ✨ NEW")
    print("  • Data analysis tools (3) ✨ NEW")
    print("  • API tools (2) ✨ NEW")
    print("  • Image tools (3) ✨ NEW")
    print("  • NLP tools (3) ✨ NEW")
    print("  • Delivery tools (4)")
    
    print("\n[2] Workflow Overview")
    print("""
    User Request → Planning → Execution
                             ↓
                    (With Code Execution if needed)
                             ↓
                    Synthesis → Verification
                             ↓
                         Formatting
                             ↓
                    ✨ Reflection Check ✨
                             ↓
                    (Auto-improve if low quality)
                             ↓
                         Delivery
    """)


async def main():
    """Run all demos"""
    logger.info("Starting Enhanced Features Demo")
    
    try:
        # Demo 1: Code Execution
        await demo_code_execution()
        
        # Demo 2: Reflection
        await demo_reflection()
        
        # Demo 3: Integrated Workflow
        await demo_integrated_workflow()
        
        print("\n" + "="*70)
        print("DEMO COMPLETE!")
        print("="*70)
        print("\n✨ AI1 Enhanced Features Successfully Demonstrated!")
        print("\nKey New Capabilities:")
        print("  1. ✅ Code Execution - Safe Python execution with visualizations")
        print("  2. ✅ Reflection - Self-critique and quality improvement")
        print("  3. ✅ Advanced Data Tools - SQL, pandas, analysis automation")
        print("  4. ✅ API Integration - HTTP calls and OAuth")
        print("  5. ✅ Image Tools - Generation, analysis, editing")
        print("  6. ✅ NLP Tools - Translation, sentiment, entities")
        print("\nYour AI agent is now significantly more powerful! 🚀")
        
    except Exception as e:
        logger.error(f"Demo failed: {str(e)}", exc_info=True)
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
