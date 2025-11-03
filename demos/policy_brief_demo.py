"""Demo: Policy Brief Generation

Demonstrates end-to-end workflow for creating a 2-page policy brief
with chart and email delivery.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.hub import ResearchHub
from loguru import logger


async def main():
    """Run policy brief demo"""
    
    logger.info("=" * 80)
    logger.info("DEMO: Policy Brief Generation")
    logger.info("=" * 80)
    
    # Initialize Research Hub
    hub = ResearchHub()
    
    # Define the goal
    goal = """
    Draft me a 2-page brief on India's EV battery policies.
    Include a chart showing battery capacity projections from the latest 
    Ministry PDF and email it to research-team@company.com.
    """
    
    logger.info(f"\nGoal: {goal.strip()}")
    
    # Execute
    try:
        result = await hub.execute(goal=goal)
        
        logger.info("\n" + "=" * 80)
        logger.info("EXECUTION RESULTS")
        logger.info("=" * 80)
        
        logger.info(f"Success: {result.success}")
        logger.info(f"Session ID: {result.session_id}")
        logger.info(f"Execution Time: {result.execution_time_seconds:.2f} seconds")
        logger.info(f"Artifact Type: {result.artifact_type}")
        
        if result.success and result.artifact:
            logger.info("\n--- ARTIFACT PREVIEW ---")
            content = result.artifact.content[:500]
            logger.info(content)
            logger.info("...")
        
        # Display metrics
        logger.info("\n--- METRICS ---")
        for key, value in result.metrics.items():
            if isinstance(value, float):
                logger.info(f"{key}: {value:.2f}")
            else:
                logger.info(f"{key}: {value}")
        
        # Display audit trail
        logger.info("\n--- AUDIT TRAIL SUMMARY ---")
        audit_trail = await hub.get_audit_trail()
        logger.info(f"Total log entries: {len(result.provenance_log)}")
        logger.info("\nFirst 3 entries:")
        for entry in result.provenance_log[:3]:
            logger.info(f"  - {entry.get('type')}: {entry.get('tool_name', entry.get('decision_type', 'N/A'))}")
        
        logger.info("\n" + "=" * 80)
        logger.info("DEMO COMPLETED SUCCESSFULLY")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"Demo failed: {str(e)}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())
