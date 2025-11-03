"""Analyst Agent - Synthesizes findings and creates drafts"""

from typing import List, Dict, Any
from dataclasses import dataclass, field
from loguru import logger
import json

from src.agents.base import BaseAgent


@dataclass
class Source:
    id: str
    type: str
    title: str
    content: str
    url: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Claim:
    text: str
    source_ids: List[str]
    confidence: float


@dataclass
class Synthesis:
    summary: str
    key_findings: List[str]
    claims: List[Claim]
    sources: List[Source]
    confidence: float


@dataclass
class InformationGap:
    description: str
    importance: str
    suggested_query: str


class AnalystAgent(BaseAgent):
    """Synthesizes findings from multiple sources"""
    
    async def synthesize(self, execution_results: Dict[str, Any]) -> Synthesis:
        sources = self._extract_sources(execution_results)
        prompt = f"Synthesize these sources:\n{json.dumps([s.__dict__ for s in sources[:5]], indent=2)}"
        
        messages = [
            {"role": "system", "content": "You are a research analyst. Synthesize sources into key findings."},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.call_llm(messages, temperature=0.5)
        return self._parse_synthesis(response, sources)
    
    def _extract_sources(self, results: Dict) -> List[Source]:
        sources = []
        for task_id, result in results.items():
            if isinstance(result, dict) and "sources" in result:
                for s in result["sources"]:
                    sources.append(Source(
                        id=f"{task_id}_{len(sources)}",
                        type=s.get("type", "web"),
                        title=s.get("title", ""),
                        content=s.get("content", "")[:500],
                        url=s.get("url", "")
                    ))
        return sources
    
    def _parse_synthesis(self, response: str, sources: List[Source]) -> Synthesis:
        return Synthesis(
            summary=response[:200],
            key_findings=[response[i:i+100] for i in range(0, min(300, len(response)), 100)],
            claims=[],
            sources=sources,
            confidence=0.8
        )
    
    async def identify_gaps(self, synthesis: Synthesis, verification) -> List[InformationGap]:
        if synthesis.confidence < 0.7:
            return [InformationGap("Low confidence findings", "high", "Additional research needed")]
        return []
    
    async def execute(self, execution_results: Dict[str, Any]) -> Synthesis:
        return await self.synthesize(execution_results)
