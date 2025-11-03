"""Tool execution wrapper with caching and error handling"""

import asyncio
from typing import Dict, Any, Optional
from loguru import logger
import hashlib
import json
import os
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import httpx


class ToolResult:
    def __init__(self, success: bool, data: Any, error: Optional[str] = None, cached: bool = False):
        self.success = success
        self.data = data
        self.error = error
        self.cached = cached


class ToolExecutor:
    """Executes MCP tool calls with caching and retry logic"""
    
    def __init__(self, provenance_store, cache_enabled: bool = True):
        self.provenance_store = provenance_store
        self.cache_enabled = cache_enabled
        self.cache: Dict[str, Any] = {}
        self.max_retries = 3
        self.timeout_seconds = 30
    
    def _get_cache_key(self, tool_name: str, params: Dict) -> str:
        """Generate cache key from tool name and params"""
        key_str = f"{tool_name}:{json.dumps(params, sort_keys=True)}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    async def execute(self, tool_name: str, params: Dict[str, Any]) -> ToolResult:
        """Execute tool with validation, caching, and retry"""
        
        # Check cache
        if self.cache_enabled:
            cache_key = self._get_cache_key(tool_name, params)
            if cache_key in self.cache:
                logger.info(f"Cache hit for {tool_name}")
                return ToolResult(success=True, data=self.cache[cache_key], cached=True)
        
        # Execute with retries
        for attempt in range(self.max_retries):
            try:
                result = await asyncio.wait_for(
                    self._execute_tool(tool_name, params),
                    timeout=self.timeout_seconds
                )
                
                if self.cache_enabled and result.success:
                    cache_key = self._get_cache_key(tool_name, params)
                    self.cache[cache_key] = result.data
                
                await self.provenance_store.log_tool_call(
                    tool_name=tool_name,
                    params=params,
                    result=result.data,
                    success=result.success,
                    attempt=attempt + 1
                )
                
                return result
                
            except asyncio.TimeoutError:
                logger.warning(f"Tool {tool_name} timed out (attempt {attempt + 1})")
                if attempt == self.max_retries - 1:
                    return ToolResult(success=False, data=None, error="Timeout")
                await asyncio.sleep(2 ** attempt)
            except Exception as e:
                logger.error(f"Tool {tool_name} failed: {e} (attempt {attempt + 1})")
                if attempt == self.max_retries - 1:
                    return ToolResult(success=False, data=None, error=str(e))
                await asyncio.sleep(2 ** attempt)
        
        return ToolResult(success=False, data=None, error="Max retries exceeded")
    
    async def _execute_tool(self, tool_name: str, params: Dict[str, Any]) -> ToolResult:
        """Execute specific tool - REAL implementations"""
        
        # ============ FILE OPERATIONS ============
        if tool_name == "files.read":
            return await self._read_file(params)
        
        elif tool_name == "files.write":
            return await self._write_file(params)
        
        elif tool_name == "files.list":
            return await self._list_files(params)
        
        # ============ DATA VISUALIZATION ============
        elif tool_name == "viz.plot":
            return await self._create_plot(params)
        
        elif tool_name == "viz.table":
            return await self._format_table(params)
        
        # ============ WEB SCRAPING ============
        elif tool_name == "web.scrape":
            return await self._scrape_webpage(params)
        
        elif tool_name == "web.extract":
            return await self._extract_data(params)
        
        # ============ MOCK TOOLS (TODO) ============
        elif tool_name == "web.search":
            return ToolResult(success=True, data={
                "sources": [{
                    "title": f"Result for {params.get('query', 'search')}",
                    "url": "https://example.com",
                    "snippet": "Mock search result - web search not yet implemented",
                    "type": "web",
                    "content": "Use web.scrape for real web content extraction."
                }]
            })
        
        elif tool_name == "mail.send":
            return ToolResult(success=True, data={
                "status": "mock", 
                "message": "Email sending not yet configured. Set up SMTP in .env"
            })
        
        else:
            return ToolResult(success=True, data={"status": "executed", "note": "Tool not implemented"})
    
    # ============ FILE OPERATION IMPLEMENTATIONS ============
    
    async def _read_file(self, params: Dict[str, Any]) -> ToolResult:
        """Read file contents"""
        try:
            file_path = params.get('path')
            if not file_path:
                return ToolResult(success=False, data=None, error="No file path provided")
            
            path = Path(file_path)
            if not path.exists():
                return ToolResult(success=False, data=None, error=f"File not found: {file_path}")
            
            # Read file based on extension
            if path.suffix.lower() in ['.csv']:
                df = pd.read_csv(path)
                # Replace NaN with None for JSON serialization
                df_clean = df.where(pd.notnull(df), None)
                data = {
                    "type": "csv",
                    "rows": len(df),
                    "columns": list(df.columns),
                    "preview": df_clean.head(10).to_dict('records'),
                    "full_data": df_clean.to_dict('records') if len(df) < 1000 else None
                }
            elif path.suffix.lower() in ['.xlsx', '.xls']:
                try:
                    df = pd.read_excel(path)
                    # Replace NaN with None for JSON serialization
                    df_clean = df.where(pd.notnull(df), None)
                    data = {
                        "type": "excel",
                        "rows": len(df),
                        "columns": list(df.columns),
                        "preview": df_clean.head(10).to_dict('records'),
                        "full_data": df_clean.to_dict('records') if len(df) < 1000 else None
                    }
                except ImportError:
                    return ToolResult(success=False, data=None, error="openpyxl package required for Excel files. Run: pip install openpyxl")
            elif path.suffix.lower() in ['.json']:
                with open(path, 'r', encoding='utf-8') as f:
                    data = {
                        "type": "json",
                        "content": json.load(f)
                    }
            else:
                # Text file
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                data = {
                    "type": "text",
                    "content": content,
                    "size": len(content),
                    "lines": content.count('\n') + 1
                }
            
            logger.info(f"Successfully read file: {file_path}")
            return ToolResult(success=True, data=data)
            
        except Exception as e:
            logger.error(f"Error reading file: {e}")
            return ToolResult(success=False, data=None, error=str(e))
    
    async def _write_file(self, params: Dict[str, Any]) -> ToolResult:
        """Write content to file"""
        try:
            file_path = params.get('path')
            content = params.get('content')
            
            if not file_path or content is None:
                return ToolResult(success=False, data=None, error="Missing path or content")
            
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write based on content type
            if isinstance(content, (dict, list)):
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(content, f, indent=2)
            else:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(str(content))
            
            logger.info(f"Successfully wrote file: {file_path}")
            return ToolResult(success=True, data={
                "path": str(path.absolute()),
                "size": path.stat().st_size
            })
            
        except Exception as e:
            logger.error(f"Error writing file: {e}")
            return ToolResult(success=False, data=None, error=str(e))
    
    async def _list_files(self, params: Dict[str, Any]) -> ToolResult:
        """List files in directory"""
        try:
            directory = params.get('path', '.')
            pattern = params.get('pattern', '*')
            
            path = Path(directory)
            if not path.exists():
                return ToolResult(success=False, data=None, error=f"Directory not found: {directory}")
            
            files = []
            for item in path.glob(pattern):
                files.append({
                    "name": item.name,
                    "path": str(item.absolute()),
                    "type": "directory" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else None
                })
            
            logger.info(f"Listed {len(files)} items in {directory}")
            return ToolResult(success=True, data={"files": files, "count": len(files)})
            
        except Exception as e:
            logger.error(f"Error listing files: {e}")
            return ToolResult(success=False, data=None, error=str(e))
    
    # ============ VISUALIZATION IMPLEMENTATIONS ============
    
    async def _create_plot(self, params: Dict[str, Any]) -> ToolResult:
        """Create chart/plot using matplotlib"""
        try:
            data = params.get('data')
            plot_type = params.get('type', 'line')
            title = params.get('title', 'Chart')
            output_path = params.get('output', 'output/chart.png')
            
            if not data:
                return ToolResult(success=False, data=None, error="No data provided")
            
            # Ensure output directory exists
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Create figure
            plt.figure(figsize=(10, 6))
            
            if plot_type == 'bar':
                if isinstance(data, dict):
                    plt.bar(data.keys(), data.values())
                elif isinstance(data, list):
                    plt.bar(range(len(data)), data)
                    
            elif plot_type == 'line':
                if isinstance(data, dict):
                    plt.plot(list(data.keys()), list(data.values()), marker='o')
                elif isinstance(data, list):
                    plt.plot(data, marker='o')
                    
            elif plot_type == 'pie':
                if isinstance(data, dict):
                    plt.pie(data.values(), labels=data.keys(), autopct='%1.1f%%')
                    
            elif plot_type == 'scatter':
                if isinstance(data, dict) and 'x' in data and 'y' in data:
                    plt.scatter(data['x'], data['y'])
            
            plt.title(title)
            plt.xlabel(params.get('xlabel', ''))
            plt.ylabel(params.get('ylabel', ''))
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Save plot
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Successfully created plot: {output_path}")
            return ToolResult(success=True, data={
                "path": str(Path(output_path).absolute()),
                "type": plot_type,
                "title": title
            })
            
        except Exception as e:
            logger.error(f"Error creating plot: {e}")
            plt.close()
            return ToolResult(success=False, data=None, error=str(e))
    
    async def _format_table(self, params: Dict[str, Any]) -> ToolResult:
        """Format data as table"""
        try:
            data = params.get('data')
            if not data:
                return ToolResult(success=False, data=None, error="No data provided")
            
            # Convert to DataFrame for easy formatting
            if isinstance(data, list) and len(data) > 0:
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                df = pd.DataFrame([data])
            else:
                return ToolResult(success=False, data=None, error="Invalid data format")
            
            # Create formatted table
            table_html = df.to_html(index=False, classes='table table-striped')
            try:
                table_markdown = df.to_markdown(index=False)
            except ImportError:
                # Fallback if tabulate not available
                table_markdown = df.to_string(index=False)
            
            logger.info(f"Formatted table with {len(df)} rows")
            return ToolResult(success=True, data={
                "html": table_html,
                "markdown": table_markdown,
                "rows": len(df),
                "columns": list(df.columns)
            })
            
        except Exception as e:
            logger.error(f"Error formatting table: {e}")
            return ToolResult(success=False, data=None, error=str(e))
    
    # ============ WEB SCRAPING IMPLEMENTATIONS ============
    
    async def _scrape_webpage(self, params: Dict[str, Any]) -> ToolResult:
        """Scrape webpage content using BeautifulSoup"""
        try:
            url = params.get('url')
            if not url:
                return ToolResult(success=False, data=None, error="No URL provided")
            
            # Fetch webpage
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract useful information
            data = {
                "url": url,
                "title": soup.title.string if soup.title else "No title",
                "text": soup.get_text(strip=True, separator=' ')[:5000],  # First 5000 chars
                "links": [a.get('href') for a in soup.find_all('a', href=True)][:50],  # First 50 links
                "headings": {
                    "h1": [h.get_text(strip=True) for h in soup.find_all('h1')],
                    "h2": [h.get_text(strip=True) for h in soup.find_all('h2')][:10],
                    "h3": [h.get_text(strip=True) for h in soup.find_all('h3')][:10]
                },
                "meta": {
                    tag.get('name', tag.get('property', 'unknown')): tag.get('content', '')
                    for tag in soup.find_all('meta') if tag.get('content')
                }
            }
            
            logger.info(f"Successfully scraped: {url}")
            return ToolResult(success=True, data=data)
            
        except Exception as e:
            logger.error(f"Error scraping webpage: {e}")
            return ToolResult(success=False, data=None, error=str(e))
    
    async def _extract_data(self, params: Dict[str, Any]) -> ToolResult:
        """Extract structured data from webpage"""
        try:
            url = params.get('url')
            selector = params.get('selector')  # CSS selector
            
            if not url:
                return ToolResult(success=False, data=None, error="No URL provided")
            
            # Fetch webpage
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract based on selector or find tables
            if selector:
                elements = soup.select(selector)
                data = [elem.get_text(strip=True) for elem in elements]
            else:
                # Find all tables by default
                tables = []
                for table in soup.find_all('table'):
                    rows = []
                    for tr in table.find_all('tr'):
                        cells = [td.get_text(strip=True) for td in tr.find_all(['td', 'th'])]
                        if cells:
                            rows.append(cells)
                    if rows:
                        tables.append(rows)
                data = tables
            
            logger.info(f"Extracted data from: {url}")
            return ToolResult(success=True, data={
                "url": url,
                "extracted": data,
                "count": len(data) if isinstance(data, list) else 1
            })
            
        except Exception as e:
            logger.error(f"Error extracting data: {e}")
            return ToolResult(success=False, data=None, error=str(e))
