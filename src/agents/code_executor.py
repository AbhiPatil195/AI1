"""Code Execution Agent - Safely executes Python code"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from loguru import logger
import ast
import sys
import io
import contextlib
import traceback
from RestrictedPython import compile_restricted, safe_globals
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from src.agents.base import BaseAgent


@dataclass
class CodeExecutionResult:
    """Result of code execution"""
    success: bool
    output: str
    errors: Optional[str]
    plots: List[str]  # List of generated plot file paths
    variables: Dict[str, Any]  # Exported variables
    execution_time: float


class SafeExecutionEnvironment:
    """Provides a safe, restricted environment for code execution"""
    
    ALLOWED_IMPORTS = {
        'pandas', 'numpy', 'matplotlib', 'math', 'statistics', 
        'datetime', 'json', 'csv', 're', 'collections'
    }
    
    BLOCKED_FUNCTIONS = {
        'exec', 'eval', 'compile', '__import__', 'open', 
        'input', 'raw_input', 'file', 'execfile'
    }
    
    def __init__(self, timeout: int = 30, max_memory_mb: int = 512):
        self.timeout = timeout
        self.max_memory_mb = max_memory_mb
        self.plots = []
    
    def validate_code(self, code: str) -> tuple[bool, Optional[str]]:
        """Validate code for safety before execution"""
        try:
            # Parse the code to AST
            tree = ast.parse(code)
            
            # Check for dangerous operations
            for node in ast.walk(tree):
                # Block dangerous imports
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split('.')[0] not in self.ALLOWED_IMPORTS:
                            return False, f"Import '{alias.name}' is not allowed"
                
                if isinstance(node, ast.ImportFrom):
                    if node.module and node.module.split('.')[0] not in self.ALLOWED_IMPORTS:
                        return False, f"Import from '{node.module}' is not allowed"
                
                # Block dangerous function calls
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in self.BLOCKED_FUNCTIONS:
                            return False, f"Function '{node.func.id}' is not allowed"
                
                # Block file operations
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == 'open':
                        return False, "File operations are not allowed"
            
            return True, None
            
        except SyntaxError as e:
            return False, f"Syntax error: {str(e)}"
    
    def execute(self, code: str, context: Dict[str, Any] = None) -> CodeExecutionResult:
        """Execute code in a safe environment"""
        import time
        start_time = time.time()
        
        # Validate code first
        is_safe, error = self.validate_code(code)
        if not is_safe:
            return CodeExecutionResult(
                success=False,
                output="",
                errors=f"Security validation failed: {error}",
                plots=[],
                variables={},
                execution_time=0.0
            )
        
        # Prepare execution environment
        exec_globals = {
            '__builtins__': safe_globals,
            'pd': pd,
            'np': np,
            'plt': plt,
            'print': print,  # We'll capture this
        }
        
        if context:
            exec_globals.update(context)
        
        exec_locals = {}
        
        # Capture stdout
        output_buffer = io.StringIO()
        error_buffer = io.StringIO()
        
        try:
            with contextlib.redirect_stdout(output_buffer), \
                 contextlib.redirect_stderr(error_buffer):
                
                # Execute the code
                exec(code, exec_globals, exec_locals)
                
                # Check for generated plots
                if plt.get_fignums():
                    plot_paths = self._save_plots()
                else:
                    plot_paths = []
            
            execution_time = time.time() - start_time
            
            # Extract interesting variables (not private, not modules)
            variables = {
                k: v for k, v in exec_locals.items()
                if not k.startswith('_') and not hasattr(v, '__module__')
            }
            
            return CodeExecutionResult(
                success=True,
                output=output_buffer.getvalue(),
                errors=None,
                plots=plot_paths,
                variables=variables,
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
            
            return CodeExecutionResult(
                success=False,
                output=output_buffer.getvalue(),
                errors=error_msg,
                plots=[],
                variables={},
                execution_time=execution_time
            )
    
    def _save_plots(self) -> List[str]:
        """Save all generated matplotlib plots"""
        import os
        from datetime import datetime
        
        plot_paths = []
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        for i, fig_num in enumerate(plt.get_fignums()):
            fig = plt.figure(fig_num)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{output_dir}/code_plot_{timestamp}_{i}.png"
            fig.savefig(filename, dpi=150, bbox_inches='tight')
            plot_paths.append(filename)
            logger.info(f"Saved plot: {filename}")
        
        plt.close('all')
        return plot_paths


class CodeExecutionAgent(BaseAgent):
    """
    Code Execution Agent
    
    Safely executes Python code for:
    - Data analysis and processing
    - Mathematical computations
    - Visualization generation
    - Algorithm testing
    - API testing
    """
    
    def __init__(self, scratchpad, provenance_store):
        super().__init__(scratchpad, provenance_store)
        self.sandbox = SafeExecutionEnvironment()
        logger.info("CodeExecutionAgent initialized")
    
    async def generate_code(self, task_description: str, context: Dict = None) -> str:
        """Generate Python code based on task description"""
        prompt = f"""Generate Python code to accomplish this task:

TASK: {task_description}

CONTEXT: {context if context else 'None'}

Requirements:
- Use pandas (pd), numpy (np), matplotlib.pyplot (plt) if needed
- Include print statements for key results
- Create visualizations if appropriate
- Handle errors gracefully
- Keep code simple and efficient

Available libraries: pandas, numpy, matplotlib, math, statistics, datetime, json, csv

Return ONLY the Python code, no explanations."""

        messages = [
            {"role": "system", "content": "You are an expert Python programmer. Generate clean, safe, efficient code."},
            {"role": "user", "content": prompt}
        ]
        
        code = await self.call_llm(messages, temperature=0.3)
        
        # Extract code block if wrapped in markdown
        if "```python" in code:
            code = code.split("```python")[1].split("```")[0].strip()
        elif "```" in code:
            code = code.split("```")[1].split("```")[0].strip()
        
        return code
    
    async def execute_code(
        self, 
        code: str, 
        context: Dict[str, Any] = None,
        auto_generate: bool = False,
        task_description: str = None
    ) -> CodeExecutionResult:
        """
        Execute Python code in a safe environment
        
        Args:
            code: Python code to execute (or task description if auto_generate=True)
            context: Variables to make available in execution environment
            auto_generate: If True, generate code from task_description
            task_description: Natural language description of what to do
        
        Returns:
            CodeExecutionResult with output, plots, and variables
        """
        logger.info("Executing code in safe environment")
        
        # Auto-generate code if requested
        if auto_generate and task_description:
            logger.info("Auto-generating code from task description")
            code = await self.generate_code(task_description, context)
            logger.debug(f"Generated code:\n{code}")
        
        # Execute the code
        result = self.sandbox.execute(code, context)
        
        # Log execution to provenance
        await self.log_decision(
            decision_type="code_execution",
            details={
                "code": code,
                "success": result.success,
                "output": result.output,
                "errors": result.errors,
                "plots_generated": len(result.plots),
                "execution_time": result.execution_time
            }
        )
        
        # Store result in scratchpad
        self.scratchpad.add_note(f"Code execution: {'success' if result.success else 'failed'}")
        if result.variables:
            self.scratchpad.update_context("code_variables", result.variables)
        
        return result
    
    async def analyze_data(self, data_file: str, analysis_type: str = "explore") -> CodeExecutionResult:
        """
        Analyze data file with specified analysis type
        
        Args:
            data_file: Path to CSV or data file
            analysis_type: Type of analysis (explore, statistical, visual, clean)
        """
        task_description = f"""Load and analyze the data file: {data_file}

Analysis type: {analysis_type}

For 'explore': Show head, shape, dtypes, describe, missing values
For 'statistical': Calculate mean, median, std, correlations
For 'visual': Create appropriate visualizations
For 'clean': Identify and handle missing values, duplicates, outliers
"""
        
        return await self.execute_code(
            code="",
            context={"data_file": data_file},
            auto_generate=True,
            task_description=task_description
        )
    
    async def test_function(self, function_code: str, test_cases: List[Dict]) -> CodeExecutionResult:
        """
        Test a function with multiple test cases
        
        Args:
            function_code: The function to test
            test_cases: List of {"input": ..., "expected": ...}
        """
        test_code = f"""{function_code}

# Test cases
test_results = []
for i, test in enumerate({test_cases}):
    try:
        result = function(test['input'])
        passed = result == test['expected']
        test_results.append({{'test': i+1, 'passed': passed, 'result': result, 'expected': test['expected']}})
    except Exception as e:
        test_results.append({{'test': i+1, 'passed': False, 'error': str(e)}})

# Print summary
for tr in test_results:
    print(f"Test {{tr['test']}}: {{'PASS' if tr['passed'] else 'FAIL'}} - {{tr}}")
"""
        
        return await self.execute_code(test_code)
    
    async def execute(self, task: Dict[str, Any]) -> CodeExecutionResult:
        """Execute method - runs code based on task"""
        if "code" in task:
            return await self.execute_code(task["code"], task.get("context"))
        elif "task_description" in task:
            return await self.execute_code(
                code="",
                context=task.get("context"),
                auto_generate=True,
                task_description=task["task_description"]
            )
        else:
            raise ValueError("Task must contain 'code' or 'task_description'")
