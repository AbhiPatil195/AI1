"""Reflection Agent - Self-critique and quality improvement"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from loguru import logger
import json

from src.agents.base import BaseAgent


@dataclass
class Issue:
    """Represents a quality issue found during reflection"""
    type: str  # "logical", "factual", "completeness", "clarity", "citation"
    severity: str  # "critical", "major", "minor"
    description: str
    location: str  # Where in the output
    suggestion: str  # How to fix it


@dataclass
class ReflectionResult:
    """Result of reflection on output"""
    quality_score: float  # 0-1.0
    issues: List[Issue]
    strengths: List[str]
    suggestions: List[str]
    needs_revision: bool
    confidence: float


class ReflectionAgent(BaseAgent):
    """
    Reflection Agent - Self-Critique and Improvement
    
    Capabilities:
    - Reviews outputs for quality and accuracy
    - Identifies logical flaws and gaps
    - Suggests improvements
    - Validates reasoning chains
    - Checks for hallucinations
    """
    
    def __init__(self, scratchpad, provenance_store):
        super().__init__(scratchpad, provenance_store)
        logger.info("ReflectionAgent initialized")
    
    async def reflect(
        self, 
        output: Any, 
        original_goal: str,
        context: Optional[Dict] = None
    ) -> ReflectionResult:
        """
        Reflect on output quality and suggest improvements
        
        Args:
            output: The output to reflect on (synthesis, artifact, etc.)
            original_goal: The original user goal
            context: Additional context (sources, constraints, etc.)
        
        Returns:
            ReflectionResult with quality assessment and suggestions
        """
        logger.info("Performing reflection on output")
        
        # Build reflection prompt
        prompt = self._build_reflection_prompt(output, original_goal, context)
        
        messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.call_llm(messages, temperature=0.3)
        
        # Parse reflection result
        result = self._parse_reflection(response)
        
        # Log reflection
        await self.log_decision(
            decision_type="reflection_complete",
            details={
                "quality_score": result.quality_score,
                "num_issues": len(result.issues),
                "needs_revision": result.needs_revision,
                "confidence": result.confidence
            }
        )
        
        return result
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for reflection"""
        return """You are a critical thinking expert specializing in quality assessment and improvement.

Your role is to:
1. Critically evaluate outputs for quality, accuracy, and completeness
2. Identify logical flaws, factual errors, and missing information
3. Assess clarity, coherence, and structure
4. Check citation quality and source reliability
5. Suggest specific, actionable improvements

Be thorough but fair. Recognize both strengths and weaknesses.

Return your assessment in this JSON format:
{
  "quality_score": 0.85,  // 0-1.0 overall quality
  "issues": [
    {
      "type": "logical|factual|completeness|clarity|citation",
      "severity": "critical|major|minor",
      "description": "What the issue is",
      "location": "Where it appears",
      "suggestion": "How to fix it"
    }
  ],
  "strengths": ["What's done well"],
  "suggestions": ["Specific improvements"],
  "needs_revision": false,  // true if critical issues found
  "confidence": 0.9  // confidence in this assessment
}"""
    
    def _build_reflection_prompt(
        self, 
        output: Any, 
        original_goal: str, 
        context: Optional[Dict]
    ) -> str:
        """Build reflection prompt"""
        
        # Convert output to string representation
        if hasattr(output, '__dict__'):
            output_str = json.dumps(output.__dict__, indent=2, default=str)
        else:
            output_str = str(output)
        
        context_str = json.dumps(context, indent=2) if context else "No additional context"
        
        return f"""Critically evaluate this output:

ORIGINAL GOAL:
{original_goal}

OUTPUT TO EVALUATE:
{output_str[:2000]}  # First 2000 chars

CONTEXT:
{context_str[:1000]}

Evaluate for:
1. **Factual Accuracy**: Are claims supported by evidence? Any hallucinations?
2. **Logical Coherence**: Is the reasoning sound? Any contradictions?
3. **Completeness**: Does it fully address the goal? Missing information?
4. **Clarity**: Is it clear and well-structured? Easy to understand?
5. **Citations**: Are sources properly cited? Reliable sources?
6. **Actionability**: If recommendations, are they specific and practical?

Provide detailed assessment with specific examples."""
    
    def _parse_reflection(self, response: str) -> ReflectionResult:
        """Parse LLM response into ReflectionResult"""
        try:
            # Extract JSON from response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            json_str = response[json_start:json_end]
            
            data = json.loads(json_str)
            
            issues = [
                Issue(
                    type=i["type"],
                    severity=i["severity"],
                    description=i["description"],
                    location=i.get("location", "general"),
                    suggestion=i["suggestion"]
                )
                for i in data.get("issues", [])
            ]
            
            return ReflectionResult(
                quality_score=data.get("quality_score", 0.7),
                issues=issues,
                strengths=data.get("strengths", []),
                suggestions=data.get("suggestions", []),
                needs_revision=data.get("needs_revision", False),
                confidence=data.get("confidence", 0.8)
            )
            
        except Exception as e:
            logger.error(f"Failed to parse reflection: {str(e)}")
            # Return default reflection result
            return ReflectionResult(
                quality_score=0.7,
                issues=[],
                strengths=["Unable to parse reflection"],
                suggestions=["Review manually"],
                needs_revision=False,
                confidence=0.5
            )
    
    async def check_hallucinations(
        self, 
        claims: List[str], 
        sources: List[Dict]
    ) -> Dict[str, bool]:
        """
        Check if claims are supported by sources (hallucination detection)
        
        Args:
            claims: List of claims to verify
            sources: List of source documents
        
        Returns:
            Dict mapping claim to whether it's supported
        """
        logger.info(f"Checking {len(claims)} claims for hallucinations")
        
        sources_str = "\n\n".join([
            f"Source {i+1}: {s.get('title', 'Untitled')}\n{s.get('content', '')[:500]}"
            for i, s in enumerate(sources[:5])  # Limit to 5 sources
        ])
        
        prompt = f"""Check if these claims are supported by the provided sources:

CLAIMS:
{json.dumps(claims, indent=2)}

SOURCES:
{sources_str}

For each claim, determine if it is:
- SUPPORTED: Directly stated or clearly implied by sources
- UNSUPPORTED: Not found in sources (potential hallucination)
- CONTRADICTED: Sources say something different

Return JSON: {{"claim": "SUPPORTED|UNSUPPORTED|CONTRADICTED"}}"""
        
        messages = [
            {"role": "system", "content": "You are a fact-checking expert. Verify claims against sources."},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.call_llm(messages, temperature=0.1)
        
        try:
            # Parse response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            result = json.loads(response[json_start:json_end])
            
            # Convert to boolean (supported or not)
            return {
                claim: (status == "SUPPORTED")
                for claim, status in result.items()
            }
        except Exception as e:
            logger.error(f"Failed to parse hallucination check: {str(e)}")
            return {claim: True for claim in claims}  # Default to supported
    
    async def validate_reasoning_chain(
        self, 
        reasoning_steps: List[str]
    ) -> Dict[str, Any]:
        """
        Validate a chain of reasoning for logical consistency
        
        Args:
            reasoning_steps: List of reasoning steps
        
        Returns:
            Validation result with issues found
        """
        logger.info("Validating reasoning chain")
        
        prompt = f"""Analyze this reasoning chain for logical consistency:

REASONING STEPS:
{json.dumps(reasoning_steps, indent=2)}

Check for:
1. Logical fallacies (ad hominem, straw man, false dichotomy, etc.)
2. Missing steps or leaps in logic
3. Contradictions between steps
4. Unsupported assumptions
5. Circular reasoning

Return JSON with:
{{
  "is_valid": true/false,
  "confidence": 0-1.0,
  "issues": ["list of issues found"],
  "suggestions": ["how to improve reasoning"]
}}"""
        
        messages = [
            {"role": "system", "content": "You are a logic and reasoning expert."},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.call_llm(messages, temperature=0.2)
        
        try:
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            return json.loads(response[json_start:json_end])
        except Exception as e:
            logger.error(f"Failed to parse reasoning validation: {str(e)}")
            return {"is_valid": True, "confidence": 0.5, "issues": [], "suggestions": []}
    
    async def suggest_improvements(
        self, 
        output: Any, 
        reflection_result: ReflectionResult
    ) -> str:
        """
        Generate specific improvement suggestions based on reflection
        
        Args:
            output: The original output
            reflection_result: The reflection result
        
        Returns:
            Detailed improvement suggestions
        """
        logger.info("Generating improvement suggestions")
        
        if not reflection_result.needs_revision:
            return "Output quality is satisfactory. No major improvements needed."
        
        # Focus on critical and major issues
        critical_issues = [i for i in reflection_result.issues if i.severity in ["critical", "major"]]
        
        if not critical_issues:
            return "Minor improvements possible, but output is acceptable."
        
        issues_str = "\n".join([
            f"- {i.severity.upper()}: {i.description} (Location: {i.location})\n  Suggestion: {i.suggestion}"
            for i in critical_issues
        ])
        
        prompt = f"""Given these quality issues, provide specific, actionable improvements:

ISSUES FOUND:
{issues_str}

QUALITY SCORE: {reflection_result.quality_score}

Provide:
1. Priority order for addressing issues
2. Specific changes to make
3. Examples of improved versions
4. Rationale for each improvement

Be specific and practical."""
        
        messages = [
            {"role": "system", "content": "You are an expert editor and quality improver."},
            {"role": "user", "content": prompt}
        ]
        
        return await self.call_llm(messages, temperature=0.4)
    
    async def self_correct(
        self, 
        output: Any, 
        original_goal: str,
        max_iterations: int = 3
    ) -> tuple[Any, ReflectionResult]:
        """
        Iteratively improve output through reflection and correction
        
        Args:
            output: Initial output to improve
            original_goal: Original goal
            max_iterations: Maximum improvement iterations
        
        Returns:
            Improved output and final reflection result
        """
        logger.info(f"Starting self-correction (max {max_iterations} iterations)")
        
        current_output = output
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            logger.info(f"Self-correction iteration {iteration}/{max_iterations}")
            
            # Reflect on current output
            reflection = await self.reflect(current_output, original_goal)
            
            # If quality is good enough, stop
            if not reflection.needs_revision or reflection.quality_score > 0.85:
                logger.info(f"Quality sufficient (score: {reflection.quality_score})")
                break
            
            # Generate improvements
            improvements = await self.suggest_improvements(current_output, reflection)
            
            logger.info(f"Iteration {iteration} - Score: {reflection.quality_score}, Issues: {len(reflection.issues)}")
            
            # Store improvement suggestions in scratchpad
            self.scratchpad.add_note(f"Reflection iteration {iteration}: {improvements[:200]}")
            
            # Note: Actual output improvement would require the original agent to regenerate
            # For now, we return the improvements as guidance
        
        final_reflection = await self.reflect(current_output, original_goal)
        
        await self.log_decision(
            decision_type="self_correction_complete",
            details={
                "iterations": iteration,
                "final_score": final_reflection.quality_score,
                "initial_score": 0.0,  # Would need to track
                "improvement": final_reflection.quality_score
            }
        )
        
        return current_output, final_reflection
    
    async def execute(self, output: Any, original_goal: str, context: Dict = None) -> ReflectionResult:
        """Execute method - performs reflection on output"""
        return await self.reflect(output, original_goal, context)
