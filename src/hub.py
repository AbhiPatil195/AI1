"""Main ResearchHub orchestrator"""

import asyncio
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
from loguru import logger

from src.agents.controller import ControllerAgent
from src.agents.analyst import AnalystAgent
from src.agents.verifier import VerifierAgent
from src.agents.formatter import FormatterAgent
from src.agents.executor import ExecutorAgent
from src.agents.code_executor import CodeExecutionAgent
from src.agents.reflection import ReflectionAgent
from src.memory.scratchpad import Scratchpad
from src.memory.vector_store import VectorStore
from src.memory.provenance import ProvenanceStore
from src.utils.evaluation import EvaluationMetrics


@dataclass
class ExecutionResult:
    """Result of a research execution"""
    success: bool
    artifact: Optional[Any]
    artifact_type: str  # "document", "email", "chart", etc.
    session_id: str
    execution_time_seconds: float
    provenance_log: List[Dict]
    metrics: Dict[str, Any]
    error: Optional[str] = None


class ResearchHub:
    """
    Main orchestrator for the Agentic Research & Execution Hub.
    
    Coordinates multiple specialist agents to:
    1. Plan complex research tasks
    2. Execute with appropriate MCP tools
    3. Verify and synthesize findings
    4. Format and deliver results
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """Initialize the Research Hub with configuration"""
        self.config = config or {}
        self.session_id = self._generate_session_id()
        
        # Initialize memory systems
        self.scratchpad = Scratchpad()
        self.vector_store = VectorStore()
        self.provenance_store = ProvenanceStore()
        
        # Initialize agents
        self.controller = ControllerAgent(self.scratchpad, self.provenance_store)
        self.analyst = AnalystAgent(self.scratchpad, self.provenance_store)
        self.verifier = VerifierAgent(self.scratchpad, self.provenance_store)
        self.formatter = FormatterAgent(self.scratchpad, self.provenance_store)
        self.executor = ExecutorAgent(self.scratchpad, self.provenance_store)
        self.code_executor = CodeExecutionAgent(self.scratchpad, self.provenance_store)
        self.reflection = ReflectionAgent(self.scratchpad, self.provenance_store)
        
        # Evaluation metrics
        self.metrics = EvaluationMetrics()
        
        # Configuration flags
        self.use_reflection = self.config.get("use_reflection", True)
        self.use_code_execution = self.config.get("use_code_execution", True)
        
        logger.info(f"ResearchHub initialized with session_id: {self.session_id}")
    
    async def execute(
        self,
        goal: str,
        context: Optional[Dict] = None,
        budget: Optional[Dict] = None
    ) -> ExecutionResult:
        """
        Execute a research goal end-to-end.
        
        Args:
            goal: Natural language description of the research task
            context: Optional context (files, preferences, constraints)
            budget: Optional resource budget (cost, time, API calls)
        
        Returns:
            ExecutionResult with artifact and metadata
        """
        start_time = datetime.now()
        logger.info(f"Executing goal: {goal}")
        
        try:
            # Store context in scratchpad
            if context:
                self.scratchpad.update_context("user_context", context)
            if budget:
                self.scratchpad.update_context("budget", budget)
            
            # Phase 1: Planning
            logger.info("Phase 1: Planning")
            plan = await self.controller.plan(goal)
            self.scratchpad.plan = plan
            logger.info(f"Generated plan with {len(plan.subtasks)} subtasks")
            
            # Phase 2: Execution
            logger.info("Phase 2: Execution")
            execution_results = await self._execute_plan(plan)
            
            # Phase 3: Synthesis
            logger.info("Phase 3: Synthesis")
            synthesis = await self.analyst.synthesize(execution_results)
            
            # Phase 4: Verification
            logger.info("Phase 4: Verification")
            verification = await self.verifier.verify(synthesis)
            
            if verification.confidence < 0.7:
                logger.warning(f"Low confidence ({verification.confidence}), requesting more evidence")
                gaps = await self.analyst.identify_gaps(synthesis, verification)
                # Execute additional research for gaps
                gap_results = await self._fill_gaps(gaps)
                synthesis = await self.analyst.synthesize({**execution_results, **gap_results})
                verification = await self.verifier.verify(synthesis)
            
            # Phase 5: Formatting
            logger.info("Phase 5: Formatting")
            artifact = await self.formatter.format(synthesis, verification, goal)
            
            # Phase 5.5: Reflection (Quality Check)
            if self.use_reflection:
                logger.info("Phase 5.5: Reflection")
                reflection_result = await self.reflection.reflect(
                    artifact, 
                    goal, 
                    context={"synthesis": synthesis, "verification": verification}
                )
                logger.info(f"Reflection score: {reflection_result.quality_score}")
                
                # If quality is low, try to improve
                if reflection_result.needs_revision and reflection_result.quality_score < 0.75:
                    logger.warning(f"Low quality detected. Issues: {len(reflection_result.issues)}")
                    # Store reflection in scratchpad for potential re-generation
                    self.scratchpad.update_context("reflection", reflection_result)
                    # Could trigger re-formatting here if needed
            
            # Phase 6: Delivery (if specified)
            logger.info("Phase 6: Delivery")
            delivery_result = await self._handle_delivery(artifact, goal)
            
            # Compute metrics
            execution_time = (datetime.now() - start_time).total_seconds()
            self.metrics.record_task_outcome(success=True)
            
            # Get provenance log
            provenance_log = await self.provenance_store.get_execution_trace(self.session_id)
            
            return ExecutionResult(
                success=True,
                artifact=artifact,
                artifact_type=artifact.type,
                session_id=self.session_id,
                execution_time_seconds=execution_time,
                provenance_log=provenance_log,
                metrics=self.metrics.compute_summary()
            )
            
        except Exception as e:
            logger.error(f"Execution failed: {str(e)}", exc_info=True)
            execution_time = (datetime.now() - start_time).total_seconds()
            self.metrics.record_task_outcome(success=False)
            
            return ExecutionResult(
                success=False,
                artifact=None,
                artifact_type="error",
                session_id=self.session_id,
                execution_time_seconds=execution_time,
                provenance_log=await self.provenance_store.get_execution_trace(self.session_id),
                metrics=self.metrics.compute_summary(),
                error=str(e)
            )
    
    async def _execute_plan(self, plan) -> Dict[str, Any]:
        """Execute all subtasks in the plan"""
        results = {}
        
        # Determine execution strategy (sequential vs parallel)
        if plan.has_dependencies():
            results = await self._execute_with_dependencies(plan)
        else:
            results = await self._execute_parallel(plan)
        
        return results
    
    async def _execute_with_dependencies(self, plan) -> Dict[str, Any]:
        """Execute tasks respecting dependencies"""
        completed = set()
        results = {}
        
        while len(completed) < len(plan.subtasks):
            # Get tasks ready to execute
            executable = plan.get_executable_tasks(completed)
            
            if not executable:
                raise RuntimeError("Circular dependency detected in plan")
            
            # Execute this batch in parallel
            batch_results = await asyncio.gather(
                *[self.executor.execute_task(task) for task in executable],
                return_exceptions=True
            )
            
            for task, result in zip(executable, batch_results):
                if isinstance(result, Exception):
                    logger.error(f"Task {task.id} failed: {result}")
                    # Try to recover or skip
                    if task.is_critical:
                        raise result
                    results[task.id] = {"status": "failed", "error": str(result)}
                else:
                    results[task.id] = result
                    self.scratchpad.store_result(task.id, result)
                
                completed.add(task.id)
        
        return results
    
    async def _execute_parallel(self, plan) -> Dict[str, Any]:
        """Execute all tasks in parallel (no dependencies)"""
        tasks = [self.executor.execute_task(task) for task in plan.subtasks]
        results_list = await asyncio.gather(*tasks, return_exceptions=True)
        
        results = {}
        for task, result in zip(plan.subtasks, results_list):
            if isinstance(result, Exception):
                logger.error(f"Task {task.id} failed: {result}")
                results[task.id] = {"status": "failed", "error": str(result)}
            else:
                results[task.id] = result
                self.scratchpad.store_result(task.id, result)
        
        return results
    
    async def _fill_gaps(self, gaps: List) -> Dict[str, Any]:
        """Execute additional research to fill information gaps"""
        logger.info(f"Filling {len(gaps)} information gaps")
        gap_tasks = await self.controller.plan_gap_filling(gaps)
        return await self._execute_plan(gap_tasks)
    
    async def _handle_delivery(self, artifact, goal: str) -> Optional[Dict]:
        """Handle delivery actions (email, calendar, etc.)"""
        # Extract delivery instructions from goal
        delivery_actions = self.controller.extract_delivery_actions(goal)
        
        if not delivery_actions:
            logger.info("No delivery actions specified")
            return None
        
        results = []
        for action in delivery_actions:
            result = await self.executor.execute_delivery(action, artifact)
            results.append(result)
        
        return {"delivery_actions": results}
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        from uuid import uuid4
        return f"session_{uuid4().hex[:12]}"
    
    async def get_audit_trail(self, session_id: Optional[str] = None) -> str:
        """Get human-readable audit trail for a session"""
        sid = session_id or self.session_id
        return await self.provenance_store.export_audit_trail(sid)
    
    async def replay_session(self, session_id: str) -> ExecutionResult:
        """Replay a previous session from provenance log"""
        logger.info(f"Replaying session: {session_id}")
        trace = await self.provenance_store.get_execution_trace(session_id)
        # TODO: Implement replay logic
        raise NotImplementedError("Session replay not yet implemented")
