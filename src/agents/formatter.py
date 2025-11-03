"""Formatter Agent - Creates final deliverable artifacts"""

from dataclasses import dataclass
from loguru import logger
from typing import List, Dict, Any

from src.agents.base import BaseAgent


@dataclass
class Artifact:
    type: str
    content: str
    format: str
    metadata: dict


class FormatterAgent(BaseAgent):
    """Formats synthesis into deliverable artifacts with professional structure"""
    
    async def format(self, synthesis, verification, goal: str) -> Artifact:
        logger.info("Formatting artifact with enhanced structure")
        
        # Determine report type from goal
        report_type = self._detect_report_type(goal)
        
        # Use LLM to create professionally formatted output
        prompt = self._build_formatting_prompt(synthesis, verification, goal, report_type)
        
        messages = [
            {"role": "system", "content": self._get_formatting_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        formatted_content = await self.call_llm(messages, temperature=0.4)
        
        return Artifact(
            type="document",
            content=formatted_content,
            format="markdown",
            metadata={
                "confidence": verification.confidence,
                "report_type": report_type
            }
        )
    
    def _detect_report_type(self, goal: str) -> str:
        """Detect what type of report to generate"""
        goal_lower = goal.lower()
        
        if "brief" in goal_lower or "executive" in goal_lower:
            return "executive_brief"
        elif "technical" in goal_lower or "detailed" in goal_lower:
            return "technical_report"
        elif "analysis" in goal_lower or "data" in goal_lower:
            return "analysis_report"
        elif "summary" in goal_lower:
            return "summary"
        else:
            return "research_report"
    
    def _get_formatting_system_prompt(self) -> str:
        """Get system prompt for formatting"""
        return """You are a professional document formatter and technical writer.

Your task is to create beautifully structured, professional reports with:

**FORMATTING RULES:**

1. **Visual Hierarchy**
   - Use # for main title
   - Use ## for major sections
   - Use ### for subsections
   - Use #### for sub-subsections

2. **Content Structure**
   - Clear introduction paragraph
   - Well-organized sections with headers
   - Bullet points for lists (use -, not *)
   - Numbered lists for sequences (use 1., 2., 3.)
   - Proper paragraphs with line breaks

3. **Tables** (Use Markdown format)
   ```
   | Header 1 | Header 2 | Header 3 |
   |----------|----------|----------|
   | Data 1   | Data 2   | Data 3   |
   ```
   - Align columns properly
   - Use clear headers
   - Add units where applicable

4. **Data Presentation**
   - Put numbers in tables
   - Use bullet points for qualitative insights
   - Bold key metrics: **2,537 GW**
   - Highlight important findings

5. **Professional Elements**
   - Executive summary box at top (use blockquotes)
   - Clear section breaks with ---
   - Proper citations [Source, Year]
   - Visual emphasis with **bold** and *italic*

6. **Report Sections** (Include as appropriate)
   - 📋 Executive Summary
   - 🎯 Introduction
   - 📊 Methodology
   - 📈 Key Findings (with tables/data)
   - 💡 Insights & Analysis
   - 🔍 Detailed Analysis
   - ✅ Conclusions
   - 📚 Recommendations
   - 🔗 References

**OUTPUT FORMAT:**
Return clean, properly formatted Markdown with clear visual structure.
Make it publication-ready and visually appealing."""
    
    def _build_formatting_prompt(
        self, 
        synthesis, 
        verification, 
        goal: str,
        report_type: str
    ) -> str:
        """Build formatting prompt"""
        
        # Extract data from synthesis
        summary = synthesis.summary if hasattr(synthesis, 'summary') else "Summary not available"
        findings = synthesis.key_findings if hasattr(synthesis, 'key_findings') else []
        sources = synthesis.sources if hasattr(synthesis, 'sources') else []
        
        return f"""Format this research into a professional {report_type.replace('_', ' ').title()}:

**ORIGINAL GOAL:**
{goal}

**RESEARCH SUMMARY:**
{summary}

**KEY FINDINGS:**
{chr(10).join([f"- {finding}" for finding in findings[:10]])}

**SOURCES:** {len(sources)} sources available
**CONFIDENCE SCORE:** {verification.confidence:.2f}

**FORMATTING REQUIREMENTS:**
1. Create a clear title based on the goal
2. Add an executive summary box at the top (use > blockquote)
3. Organize content into logical sections with ## headers
4. Present any numerical data in well-formatted tables
5. Use bullet points for key insights
6. Add proper visual hierarchy
7. Include all sources at the end
8. Make it visually appealing and easy to scan
9. Use **bold** for key metrics and findings
10. Add section separators (---) between major sections

**IMPORTANT:**
- Tables must use proper Markdown syntax with | and alignment
- Bullet points use - not *
- Numbers should be formatted clearly (e.g., 2,537 GW)
- Every section needs a descriptive header
- Add emojis to section headers for visual appeal (📊 📈 💡 🎯 ✅)

Generate the formatted report now:"""
    
    async def execute(self, synthesis, verification, goal: str) -> Artifact:
        return await self.format(synthesis, verification, goal)
