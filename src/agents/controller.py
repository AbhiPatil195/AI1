"""Controller Agent - Plans and orchestrates task execution"""

from typing import List, Dict, Any, Set
from dataclasses import dataclass, field
from loguru import logger
import json

from src.agents.base import BaseAgent


@dataclass
class Task:
    """Represents a single task in the execution plan"""
    id: str
    type: str  # "search", "retrieve", "extract", "analyze", "visualize", "format", "verify", "deliver"
    description: str
    tool: str
    params: Dict[str, Any]
    depends_on: List[str] = field(default_factory=list)
    is_critical: bool = True
    estimated_cost: float = 0.0
    estimated_latency: float = 0.0


@dataclass
class ExecutionPlan:
    """Complete execution plan with dependencies"""
    goal: str
    subtasks: List[Task]
    total_estimated_cost: float = 0.0
    total_estimated_latency: float = 0.0
    
    def has_dependencies(self) -> bool:
        """Check if any tasks have dependencies"""
        return any(task.depends_on for task in self.subtasks)
    
    def get_executable_tasks(self, completed: Set[str]) -> List[Task]:
        """Get tasks that can be executed given completed tasks"""
        executable = []
        for task in self.subtasks:
            if task.id not in completed:
                # Check if all dependencies are completed
                if all(dep in completed for dep in task.depends_on):
                    executable.append(task)
        return executable


class ControllerAgent(BaseAgent):
    """
    Controller Agent - Planner and Arbiter
    
    Responsibilities:
    - Parse user goals into structured execution plans
    - Decompose complex requests into atomic subtasks
    - Route subtasks to specialist agents
    - Manage dependencies between subtasks
    - Monitor progress and handle failures
    """
    
    def __init__(self, scratchpad, provenance_store):
        super().__init__(scratchpad, provenance_store)
        logger.info("ControllerAgent initialized")
    
    async def plan(self, goal: str) -> ExecutionPlan:
        """
        Convert user goal into structured execution plan.
        
        Args:
            goal: Natural language goal from user
        
        Returns:
            ExecutionPlan with subtasks and dependencies
        """
        logger.info(f"Planning for goal: {goal}")
        
        # Build planning prompt
        prompt = self._build_planning_prompt(goal)
        
        # Call LLM to generate plan
        messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.call_llm(messages, temperature=0.3)
        
        # Parse plan from response
        plan = self._parse_plan(response, goal)
        
        await self.log_decision("plan_created", {
            "goal": goal,
            "num_subtasks": len(plan.subtasks),
            "estimated_cost": plan.total_estimated_cost,
            "estimated_latency": plan.total_estimated_latency
        })
        
        return plan
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for planning"""
        return """You are a task planning expert. Your job is to break down complex research goals into structured execution plans.

For each goal, create a JSON plan with subtasks that include:
- id: unique task identifier (t1, t2, etc.)
- type: one of [search, retrieve, extract, analyze, visualize, format, verify, deliver]
- description: what this task does
- tool: which MCP tool to use (e.g., web.search, files.read, viz.plot)
- params: dictionary of parameters for the tool
- depends_on: list of task IDs this depends on (empty if none)
- is_critical: whether failure should stop execution

Available tool categories:
- web.*: web.search, web.open, web.extract_table
- files.*: files.read, files.write, files.convert_pdf_to_images
- vector.*: vector.upsert, vector.query
- viz.*: viz.plot, viz.create_diagram
- mail.*: mail.send
- calendar.*: calendar.create_event

Return ONLY a JSON object with this structure:
{
  "subtasks": [
    {
      "id": "t1",
      "type": "search",
      "description": "...",
      "tool": "web.search",
      "params": {...},
      "depends_on": [],
      "is_critical": true
    }
  ]
}"""
    
    def _build_planning_prompt(self, goal: str) -> str:
        """Build planning prompt with examples"""
        return f"""Create an execution plan for this goal:

GOAL: {goal}

Break this down into subtasks. Think about:
1. What information needs to be gathered? (search, retrieve)
2. What needs to be extracted or processed? (extract, analyze)
3. What visualizations are needed? (visualize)
4. How should results be formatted? (format)
5. How should they be verified? (verify)
6. How should they be delivered? (deliver)

Consider dependencies between tasks. For example:
- Must search before retrieving specific documents
- Must extract data before visualizing
- Must analyze before formatting
- Must format before delivering

Return the plan as JSON."""
    
    def _parse_plan(self, response: str, goal: str) -> ExecutionPlan:
        """Parse LLM response into ExecutionPlan"""
        try:
            # Extract JSON from response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            json_str = response[json_start:json_end]
            
            data = json.loads(json_str)
            
            tasks = []
            total_cost = 0.0
            total_latency = 0.0
            
            for task_data in data["subtasks"]:
                task = Task(
                    id=task_data["id"],
                    type=task_data["type"],
                    description=task_data["description"],
                    tool=task_data["tool"],
                    params=task_data.get("params", {}),
                    depends_on=task_data.get("depends_on", []),
                    is_critical=task_data.get("is_critical", True)
                )
                
                # Estimate cost and latency (simplified)
                task.estimated_cost = self._estimate_task_cost(task)
                task.estimated_latency = self._estimate_task_latency(task)
                
                total_cost += task.estimated_cost
                total_latency += task.estimated_latency
                
                tasks.append(task)
            
            # Validate dependencies
            task_ids = {t.id for t in tasks}
            for task in tasks:
                for dep in task.depends_on:
                    if dep not in task_ids:
                        raise ValueError(f"Task {task.id} depends on non-existent task {dep}")
            
            return ExecutionPlan(
                goal=goal,
                subtasks=tasks,
                total_estimated_cost=total_cost,
                total_estimated_latency=total_latency
            )
            
        except Exception as e:
            logger.error(f"Failed to parse plan: {str(e)}")
            raise ValueError(f"Could not parse execution plan: {str(e)}")
    
    def _estimate_task_cost(self, task: Task) -> float:
        """Estimate cost for a task (USD)"""
        # Simplified cost estimation
        cost_map = {
            "search": 0.01,
            "retrieve": 0.02,
            "extract": 0.05,
            "analyze": 0.10,
            "visualize": 0.03,
            "format": 0.05,
            "verify": 0.08,
            "deliver": 0.01
        }
        return cost_map.get(task.type, 0.05)
    
    def _estimate_task_latency(self, task: Task) -> float:
        """Estimate latency for a task (seconds)"""
        latency_map = {
            "search": 2.0,
            "retrieve": 5.0,
            "extract": 10.0,
            "analyze": 15.0,
            "visualize": 5.0,
            "format": 3.0,
            "verify": 10.0,
            "deliver": 2.0
        }
        return latency_map.get(task.type, 5.0)
    
    async def plan_gap_filling(self, gaps: List) -> ExecutionPlan:
        """Create a plan to fill information gaps"""
        logger.info(f"Planning gap filling for {len(gaps)} gaps")
        
        gap_descriptions = [g.description for g in gaps]
        goal = f"Fill these information gaps: {', '.join(gap_descriptions)}"
        
        return await self.plan(goal)
    
    def extract_delivery_actions(self, goal: str) -> List[Dict]:
        """Extract delivery actions from goal (email, calendar, etc.)"""
        delivery_actions = []
        
        goal_lower = goal.lower()
        
        # Check for email
        if "email" in goal_lower or "send" in goal_lower:
            delivery_actions.append({"type": "email", "detected": True})
        
        # Check for calendar
        if "calendar" in goal_lower or "schedule" in goal_lower or "meeting" in goal_lower:
            delivery_actions.append({"type": "calendar", "detected": True})
        
        # Check for export
        if "export" in goal_lower or "save to" in goal_lower:
            delivery_actions.append({"type": "export", "detected": True})
        
        return delivery_actions
    
    async def execute(self, goal: str) -> ExecutionPlan:
        """Execute method - creates plan from goal"""
        return await self.plan(goal)
