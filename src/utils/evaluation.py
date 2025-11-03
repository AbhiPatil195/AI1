"""Evaluation metrics and scoring"""

from typing import List, Dict, Any
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class ToolCallMetric:
    """Metrics for a single tool call"""
    tool_name: str
    latency_ms: float
    retries: int
    success: bool
    cached: bool = False


@dataclass
class UsabilityScore:
    """Usability scoring on 5-point scale"""
    clarity: int  # 1-5
    completeness: int  # 1-5
    formatting: int  # 1-5
    traceability: int  # 1-5
    
    def overall(self) -> float:
        """Compute overall score"""
        return (self.clarity + self.completeness + self.formatting + self.traceability) / 4.0


@dataclass
class MetricsSummary:
    """Summary of all collected metrics"""
    task_success_rate: float
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    avg_tool_calls_per_task: float
    avg_latency_per_task: float
    cache_hit_rate: float
    avg_factuality_score: float
    avg_citation_coverage: float
    avg_usability_score: float


class EvaluationMetrics:
    """Collects and computes evaluation metrics"""
    
    def __init__(self):
        self.task_success_count = 0
        self.task_failure_count = 0
        self.tool_calls: List[ToolCallMetric] = []
        self.factuality_scores: List[float] = []
        self.citation_coverage_scores: List[float] = []
        self.usability_scores: List[UsabilityScore] = []
        logger.info("EvaluationMetrics initialized")
    
    def record_task_outcome(self, success: bool):
        """Record task success or failure"""
        if success:
            self.task_success_count += 1
        else:
            self.task_failure_count += 1
        logger.debug(f"Task outcome recorded: {'success' if success else 'failure'}")
    
    def record_tool_call(
        self,
        tool: str,
        latency_ms: float,
        retries: int,
        success: bool,
        cached: bool = False
    ):
        """Record a tool call metric"""
        metric = ToolCallMetric(
            tool_name=tool,
            latency_ms=latency_ms,
            retries=retries,
            success=success,
            cached=cached
        )
        self.tool_calls.append(metric)
    
    def record_factuality(self, score: float, citation_coverage: float):
        """Record factuality and citation metrics"""
        self.factuality_scores.append(score)
        self.citation_coverage_scores.append(citation_coverage)
        logger.debug(f"Factuality: {score:.2f}, Citations: {citation_coverage:.2f}")
    
    def record_usability(
        self,
        clarity: int,
        completeness: int,
        formatting: int,
        traceability: int
    ):
        """Record usability scores"""
        score = UsabilityScore(
            clarity=clarity,
            completeness=completeness,
            formatting=formatting,
            traceability=traceability
        )
        self.usability_scores.append(score)
        logger.debug(f"Usability overall: {score.overall():.2f}")
    
    def compute_summary(self) -> Dict[str, Any]:
        """Compute summary statistics"""
        total_tasks = self.task_success_count + self.task_failure_count
        
        if total_tasks == 0:
            return {
                "task_success_rate": 0.0,
                "total_tasks": 0,
                "message": "No tasks executed yet"
            }
        
        # Task success rate
        success_rate = self.task_success_count / total_tasks if total_tasks > 0 else 0.0
        
        # Tool call metrics
        avg_calls = len(self.tool_calls) / total_tasks if total_tasks > 0 else 0.0
        avg_latency = (
            sum(tc.latency_ms for tc in self.tool_calls) / len(self.tool_calls)
            if self.tool_calls else 0.0
        )
        cache_hits = sum(1 for tc in self.tool_calls if tc.cached)
        cache_hit_rate = cache_hits / len(self.tool_calls) if self.tool_calls else 0.0
        
        # Factuality metrics
        avg_factuality = (
            sum(self.factuality_scores) / len(self.factuality_scores)
            if self.factuality_scores else 0.0
        )
        avg_citation = (
            sum(self.citation_coverage_scores) / len(self.citation_coverage_scores)
            if self.citation_coverage_scores else 0.0
        )
        
        # Usability metrics
        avg_usability = (
            sum(us.overall() for us in self.usability_scores) / len(self.usability_scores)
            if self.usability_scores else 0.0
        )
        
        summary = {
            "task_success_rate": success_rate,
            "total_tasks": total_tasks,
            "successful_tasks": self.task_success_count,
            "failed_tasks": self.task_failure_count,
            "avg_tool_calls_per_task": avg_calls,
            "avg_latency_ms": avg_latency,
            "cache_hit_rate": cache_hit_rate,
            "avg_factuality_score": avg_factuality,
            "avg_citation_coverage": avg_citation,
            "avg_usability_score": avg_usability
        }
        
        logger.info(f"Metrics summary: {success_rate:.1%} success rate, {avg_calls:.1f} avg tool calls")
        return summary
    
    def reset(self):
        """Reset all metrics"""
        self.task_success_count = 0
        self.task_failure_count = 0
        self.tool_calls.clear()
        self.factuality_scores.clear()
        self.citation_coverage_scores.clear()
        self.usability_scores.clear()
        logger.info("Metrics reset")
