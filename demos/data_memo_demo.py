"""Demo: Data Memo Creation

Demonstrates creating charts from CSV/PDF and generating a memo.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.hub import ResearchHub
from loguru import logger


async def main():
    """Run data memo demo"""
    
    logger.info("=" * 80)
    logger.info("DEMO: Data Memo Creation")
    logger.info("=" * 80)
    
    hub = ResearchHub()
    
    goal = """
    From the quarterly_sales.csv file, create 2 charts:
    1. Bar chart of sales by region
    2. Line chart of monthly trends
    
    Then create a one-page executive memo summarizing the insights
    and email it to executives@company.com.
    """
    
    logger.info(f"\nGoal: {goal.strip()}")
    
    try:
        result = await hub.execute(
            goal=goal,
            context={
                "data_file": "./data/quarterly_sales.csv"
            }
        )
        
        logger.info("\n" + "=" * 80)
        logger.info("RESULTS")
        logger.info("=" * 80)
        logger.info(f"Success: {result.success}")
        logger.info(f"Execution Time: {result.execution_time_seconds:.2f}s")
        
        if result.success:
            logger.info(f"\nGenerated artifact: {result.artifact_type}")
            logger.info(f"Metrics: {result.metrics}")
        
        logger.info("\n" + "=" * 80)
        logger.info("DEMO COMPLETED")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())
