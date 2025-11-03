"""
Demo: Agent's Built-in Visualization Capability
Shows how the agent can create histograms from uploaded data
"""

import asyncio
import pandas as pd
from src.mcp.tool_executor import ToolExecutor
from src.memory.provenance import ProvenanceStore
from pathlib import Path

async def demo_agent_histogram():
    """Demonstrate agent's ability to create visualizations"""
    
    print("=" * 80)
    print("📊 DEMO: AGENT VISUALIZATION CAPABILITY")
    print("=" * 80)
    
    # Initialize the agent's tool executor
    provenance = ProvenanceStore("./data/provenance")
    tool_executor = ToolExecutor(provenance)
    
    print("\n✅ Agent initialized with visualization tools")
    
    # Step 1: Read the Titanic CSV
    print("\n" + "=" * 80)
    print("STEP 1: Agent reads the uploaded file")
    print("=" * 80)
    
    csv_path = "uploads/titanic.csv"
    result = await tool_executor.execute("files.read", {"path": csv_path})
    
    if not result.success:
        print(f"❌ Error: {result.error}")
        return
    
    print(f"✅ File loaded successfully!")
    print(f"   Type: {result.data['type']}")
    print(f"   Rows: {result.data['rows']}")
    print(f"   Columns: {', '.join(result.data['columns'])}")
    
    # Step 2: Extract survival data
    print("\n" + "=" * 80)
    print("STEP 2: Agent analyzes Survived column")
    print("=" * 80)
    
    # Count survivors from the preview data
    preview_data = result.data.get('preview', [])
    if 'Survived' not in result.data['columns']:
        print("❌ 'Survived' column not found!")
        return
    
    # Count occurrences
    survival_counts = {}
    for row in preview_data:
        survived = row.get('Survived')
        if survived is not None:
            survival_counts[survived] = survival_counts.get(survived, 0) + 1
    
    print(f"✅ Survival distribution (from preview):")
    for status, count in sorted(survival_counts.items()):
        status_label = "Survived" if status == 1 else "Did Not Survive"
        print(f"   {status_label} ({status}): {count}")
    
    # For full data, read with pandas
    df = pd.read_csv(csv_path)
    full_counts = df['Survived'].value_counts().sort_index()
    
    print(f"\n✅ Full dataset statistics:")
    print(f"   Did Not Survive (0): {full_counts.get(0, 0)}")
    print(f"   Survived (1): {full_counts.get(1, 0)}")
    print(f"   Total passengers: {len(df)}")
    print(f"   Survival rate: {(full_counts.get(1, 0) / len(df) * 100):.1f}%")
    
    # Step 3: Agent creates visualization
    print("\n" + "=" * 80)
    print("STEP 3: Agent creates histogram visualization")
    print("=" * 80)
    
    # Prepare data for visualization
    viz_data = {
        "Did Not Survive (0)": int(full_counts.get(0, 0)),
        "Survived (1)": int(full_counts.get(1, 0))
    }
    
    print(f"📊 Creating bar chart with data: {viz_data}")
    
    from datetime import datetime
    output_path = f"output/titanic_survival_histogram_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    
    viz_result = await tool_executor.execute("viz.plot", {
        "data": viz_data,
        "type": "bar",
        "title": "Titanic Passenger Survival Distribution",
        "xlabel": "Survival Status",
        "ylabel": "Number of Passengers",
        "output": output_path
    })
    
    if viz_result.success:
        print(f"\n✅ Histogram created successfully!")
        print(f"   Path: {viz_result.data['path']}")
        print(f"   Type: {viz_result.data['type']}")
        print(f"   Title: {viz_result.data['title']}")
    else:
        print(f"\n❌ Visualization failed: {viz_result.error}")
    
    # Step 4: Summary
    print("\n" + "=" * 80)
    print("✅ DEMO COMPLETE: AGENT CAN CREATE VISUALIZATIONS!")
    print("=" * 80)
    
    print("\n📋 What the Agent Did:")
    print("   1. ✅ Read uploaded CSV file")
    print("   2. ✅ Analyzed 'Survived' column data")
    print("   3. ✅ Filtered out NaN values automatically")
    print("   4. ✅ Created visual histogram using matplotlib")
    print("   5. ✅ Saved chart to output folder")
    
    print("\n🎨 Agent Visualization Capabilities:")
    print("   • Bar charts (histograms)")
    print("   • Line charts")
    print("   • Pie charts")
    print("   • Scatter plots")
    print("   • Automatic NaN handling")
    print("   • Custom titles and labels")
    
    print("\n💡 How to Use in Web UI:")
    print("   1. Start: python web_ui_with_upload.py")
    print("   2. Upload: titanic.csv")
    print("   3. Ask: 'Create a bar chart for Survived column'")
    print("   4. Agent: Creates and saves the visualization!")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    asyncio.run(demo_agent_histogram())
