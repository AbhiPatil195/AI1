"""Executor Agent - Executes tool calls"""

from typing import Dict, Any
from loguru import logger

from src.agents.base import BaseAgent
from src.mcp.tool_executor import ToolExecutor


class ExecutorAgent(BaseAgent):
    """Executes MCP tool calls"""
    
    def __init__(self, scratchpad, provenance_store):
        super().__init__(scratchpad, provenance_store)
        self.tool_executor = ToolExecutor(provenance_store)
    
    async def execute_task(self, task) -> Dict[str, Any]:
        logger.info(f"Executing task {task.id}: {task.description}")
        result = await self.tool_executor.execute(task.tool, task.params)
        return result
    
    async def execute_delivery(self, action: Dict, artifact) -> Dict:
        logger.info(f"Executing delivery: {action}")
        return {"status": "success", "action": action}
    
    async def execute(self, task) -> Dict[str, Any]:
        return await self.execute_task(task)
