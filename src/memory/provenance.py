"""Provenance store for audit logging and replay"""

from typing import List, Dict, Any
from datetime import datetime
from loguru import logger
import json
import os
import aiofiles


class ProvenanceStore:
    """Immutable log of all operations for audit and replay"""
    
    def __init__(self, log_dir: Optional[str] = None):
        self.log_dir = log_dir or os.getenv("PROVENANCE_LOG_DIR", "./data/provenance")
        os.makedirs(self.log_dir, exist_ok=True)
        logger.info(f"ProvenanceStore initialized (log_dir: {self.log_dir})")
    
    def _get_log_path(self, session_id: str) -> str:
        """Get path to log file for session"""
        return os.path.join(self.log_dir, f"{session_id}.jsonl")
    
    async def log_tool_call(
        self,
        tool_name: str,
        params: Dict,
        result: Any,
        success: bool,
        attempt: int = 1,
        session_id: str = "default"
    ):
        """Log a tool call"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "type": "tool_call",
            "tool_name": tool_name,
            "params": params,
            "result": result if success else None,
            "error": result if not success else None,
            "success": success,
            "attempt": attempt
        }
        await self._write_entry(session_id, entry)
    
    async def log_agent_decision(
        self,
        agent: str,
        decision_type: str,
        details: Dict,
        session_id: str = "default"
    ):
        """Log an agent decision"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "type": "agent_decision",
            "agent": agent,
            "decision_type": decision_type,
            "details": details
        }
        await self._write_entry(session_id, entry)
    
    async def _write_entry(self, session_id: str, entry: Dict):
        """Write entry to JSONL file"""
        log_path = self._get_log_path(session_id)
        try:
            async with aiofiles.open(log_path, mode='a') as f:
                await f.write(json.dumps(entry) + '\n')
        except Exception as e:
            logger.error(f"Failed to write provenance entry: {e}")
    
    async def get_execution_trace(self, session_id: str) -> List[Dict]:
        """Get full execution trace for a session"""
        log_path = self._get_log_path(session_id)
        if not os.path.exists(log_path):
            return []
        
        entries = []
        try:
            async with aiofiles.open(log_path, mode='r') as f:
                async for line in f:
                    if line.strip():
                        entries.append(json.loads(line))
        except Exception as e:
            logger.error(f"Failed to read provenance log: {e}")
        
        return entries
    
    async def export_audit_trail(self, session_id: str) -> str:
        """Export human-readable audit trail"""
        entries = await self.get_execution_trace(session_id)
        
        lines = [
            f"# Audit Trail for Session: {session_id}",
            f"Total entries: {len(entries)}\n"
        ]
        
        for i, entry in enumerate(entries, 1):
            lines.append(f"## Entry {i}: {entry.get('type', 'unknown')}")
            lines.append(f"Timestamp: {entry.get('timestamp')}")
            
            if entry['type'] == 'tool_call':
                lines.append(f"Tool: {entry.get('tool_name')}")
                lines.append(f"Success: {entry.get('success')}")
                lines.append(f"Attempt: {entry.get('attempt')}")
            elif entry['type'] == 'agent_decision':
                lines.append(f"Agent: {entry.get('agent')}")
                lines.append(f"Decision: {entry.get('decision_type')}")
            
            lines.append("")
        
        return "\n".join(lines)
