"""Demo: Literature Review

Demonstrates comparing multiple papers and creating a comparison matrix.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.hub import ResearchHub
from loguru import logger


async def main():
    """Run literature review demo"""
    
    logger.info("=" * 80)
    logger.info("DEMO: Literature Review")
    logger.info("=" * 80)
    
    hub = ResearchHub()
    
    goal = """
    Compare these 4 papers on transformer architectures:
    1. "Attention is All You Need"
    2. "BERT: Pre-training of Deep Bidirectional Transformers"
    3. "GPT-3: Language Models are Few-Shot Learners"
    4. "LLaMA: Open and Efficient Foundation Language Models"
    
    Produce a comparison matrix with columns:
    - Model architecture
    - Training dataset
    - Parameter count
    - Key innovations
    - Performance metrics
    
    Highlight any contradictions or disagreements between papers.
    Export as a Google Doc.
    """
    
    logger.info(f"\nGoal: {goal.strip()}")
    
    try:
        result = await hub.execute(goal=goal)
        
        logger.info("\n" + "=" * 80)
        logger.info("RESULTS")
        logger.info("=" * 80)
        logger.info(f"Success: {result.success}")
        logger.info(f"Papers analyzed: 4")
        logger.info(f"Execution Time: {result.execution_time_seconds:.2f}s")
        
        if result.success and result.artifact:
            logger.info("\n--- COMPARISON MATRIX PREVIEW ---")
            logger.info(result.artifact.content[:800])
        
        logger.info("\n" + "=" * 80)
        logger.info("DEMO COMPLETED")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())
