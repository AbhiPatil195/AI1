"""Short-term memory scratchpad for active sessions"""

from typing import Dict, List, Any, Optional
from loguru import logger


class Scratchpad:
    """In-memory store for active session state"""
    
    def __init__(self):
        self.plan: Optional[Any] = None
        self.intermediate_results: Dict[str, Any] = {}
        self.notes: List[str] = []
        self.context: Dict[str, Any] = {}
        logger.info("Scratchpad initialized")
    
    def add_note(self, note: str):
        """Add a note to the scratchpad"""
        self.notes.append(note)
        logger.debug(f"Note added: {note[:100]}")
    
    def store_result(self, task_id: str, result: Any):
        """Store an intermediate result"""
        self.intermediate_results[task_id] = result
        logger.debug(f"Result stored for task: {task_id}")
    
    def get_result(self, task_id: str) -> Optional[Any]:
        """Retrieve a stored result"""
        return self.intermediate_results.get(task_id)
    
    def update_context(self, key: str, value: Any):
        """Update context variable"""
        self.context[key] = value
        logger.debug(f"Context updated: {key}")
    
    def get_context(self, key: str) -> Optional[Any]:
        """Get context variable"""
        return self.context.get(key)
    
    def clear(self):
        """Clear all scratchpad data"""
        self.plan = None
        self.intermediate_results.clear()
        self.notes.clear()
        self.context.clear()
        logger.info("Scratchpad cleared")
    
    def summary(self) -> Dict[str, Any]:
        """Get summary of scratchpad state"""
        return {
            "has_plan": self.plan is not None,
            "num_results": len(self.intermediate_results),
            "num_notes": len(self.notes),
            "context_keys": list(self.context.keys())
        }
