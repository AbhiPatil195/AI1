"""MCP Tool Registry with JSON schemas"""

TOOL_REGISTRY = {
    "web.search": {
        "description": "Search the web and return top results with URLs and dates",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "recency_days": {"type": "integer", "minimum": 0, "description": "Filter to recent N days"},
                "max_results": {"type": "integer", "default": 10, "description": "Maximum results to return"}
            },
            "required": ["query"]
        },
        "output_schema": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "url": {"type": "string"},
                    "snippet": {"type": "string"},
                    "date": {"type": "string"}
                }
            }
        }
    },
    "web.open": {
        "description": "Open URL and extract full content",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "extract_images": {"type": "boolean", "default": False}
            },
            "required": ["url"]
        }
    },
    "web.extract_table": {
        "description": "Extract table data from web page or PDF",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "table_index": {"type": "integer", "default": 0}
            },
            "required": ["url"]
        }
    },
    "files.read": {
        "description": "Read local file content",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"}
            },
            "required": ["path"]
        }
    },
    "files.write": {
        "description": "Write content to local file",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["path", "content"]
        }
    },
    "files.convert_pdf_to_images": {
        "description": "Convert PDF pages to images",
        "input_schema": {
            "type": "object",
            "properties": {
                "pdf_path": {"type": "string"},
                "output_dir": {"type": "string"}
            },
            "required": ["pdf_path"]
        }
    },
    "vector.upsert": {
        "description": "Store document embeddings in vector database",
        "input_schema": {
            "type": "object",
            "properties": {
                "documents": {"type": "array"},
                "metadata": {"type": "array"}
            },
            "required": ["documents"]
        }
    },
    "vector.query": {
        "description": "Semantic search over stored documents",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "top_k": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        }
    },
    "viz.plot": {
        "description": "Generate chart from data (PNG/SVG)",
        "input_schema": {
            "type": "object",
            "properties": {
                "data": {"type": "object"},
                "chart_type": {"type": "string", "enum": ["bar", "line", "pie", "scatter"]},
                "title": {"type": "string"},
                "output_path": {"type": "string"}
            },
            "required": ["data", "chart_type"]
        }
    },
    "viz.create_diagram": {
        "description": "Create diagram from specification",
        "input_schema": {
            "type": "object",
            "properties": {
                "spec": {"type": "string"},
                "format": {"type": "string", "enum": ["mermaid", "graphviz"]}
            },
            "required": ["spec"]
        }
    },
    "mail.send": {
        "description": "Send email",
        "input_schema": {
            "type": "object",
            "properties": {
                "to": {"type": "string"},
                "subject": {"type": "string"},
                "body": {"type": "string"},
                "attachments": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["to", "subject", "body"]
        }
    },
    "calendar.create_event": {
        "description": "Create calendar event",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "start_time": {"type": "string"},
                "duration_minutes": {"type": "integer"},
                "attendees": {"type": "array"}
            },
            "required": ["title", "start_time"]
        }
    },
    "docs.export": {
        "description": "Export document to Google Docs or Notion",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string"},
                "platform": {"type": "string", "enum": ["google_docs", "notion"]},
                "title": {"type": "string"}
            },
            "required": ["content", "platform"]
        }
    },
    "policy.check": {
        "description": "Check content for PII, secrets, and compliance",
        "input_schema": {
            "type": "object",
            "properties": {
                "content": {"type": "string"},
                "checks": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["content"]
        }
    },
    
    # Code Execution Tools
    "code.execute": {
        "description": "Execute Python code in a safe sandboxed environment",
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Python code to execute"},
                "context": {"type": "object", "description": "Variables to make available"},
                "timeout": {"type": "integer", "default": 30, "description": "Max execution time in seconds"}
            },
            "required": ["code"]
        }
    },
    "code.generate_and_execute": {
        "description": "Generate Python code from task description and execute it",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_description": {"type": "string", "description": "What the code should do"},
                "context": {"type": "object", "description": "Available variables"}
            },
            "required": ["task_description"]
        }
    },
    
    # Advanced Data Tools
    "data.sql_query": {
        "description": "Execute SQL query on a database",
        "input_schema": {
            "type": "object",
            "properties": {
                "connection_string": {"type": "string", "description": "Database connection string"},
                "query": {"type": "string", "description": "SQL query to execute"},
                "params": {"type": "object", "description": "Query parameters"}
            },
            "required": ["connection_string", "query"]
        }
    },
    "data.pandas_process": {
        "description": "Process data with pandas operations",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to data file (CSV, Excel, JSON)"},
                "operations": {
                    "type": "array",
                    "description": "List of operations to perform",
                    "items": {"type": "object"}
                }
            },
            "required": ["file_path", "operations"]
        }
    },
    "data.analyze": {
        "description": "Automated data analysis and insights",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "analysis_type": {
                    "type": "string",
                    "enum": ["explore", "statistical", "visual", "clean"],
                    "default": "explore"
                }
            },
            "required": ["file_path"]
        }
    },
    
    # API Tools
    "api.call": {
        "description": "Make HTTP API call",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "method": {"type": "string", "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"], "default": "GET"},
                "headers": {"type": "object"},
                "body": {"type": "object"},
                "timeout": {"type": "integer", "default": 30}
            },
            "required": ["url"]
        }
    },
    "api.authenticate": {
        "description": "Handle OAuth authentication",
        "input_schema": {
            "type": "object",
            "properties": {
                "provider": {"type": "string", "enum": ["google", "github", "microsoft"]},
                "scopes": {"type": "array", "items": {"type": "string"}}
            },
            "required": ["provider"]
        }
    },
    
    # Image Tools
    "image.generate": {
        "description": "Generate images using AI (DALL-E, Stable Diffusion)",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Image generation prompt"},
                "model": {"type": "string", "enum": ["dall-e-3", "stable-diffusion"], "default": "dall-e-3"},
                "size": {"type": "string", "enum": ["256x256", "512x512", "1024x1024"], "default": "1024x1024"},
                "style": {"type": "string", "enum": ["natural", "vivid", "photorealistic"], "default": "natural"}
            },
            "required": ["prompt"]
        }
    },
    "image.analyze": {
        "description": "Analyze image with vision model",
        "input_schema": {
            "type": "object",
            "properties": {
                "image_path": {"type": "string"},
                "tasks": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["ocr", "object_detection", "caption", "describe"]}
                }
            },
            "required": ["image_path"]
        }
    },
    "image.edit": {
        "description": "Edit and manipulate images",
        "input_schema": {
            "type": "object",
            "properties": {
                "image_path": {"type": "string"},
                "operations": {
                    "type": "array",
                    "items": {"type": "object"}
                }
            },
            "required": ["image_path", "operations"]
        }
    },
    
    # NLP Tools
    "nlp.translate": {
        "description": "Translate text to another language",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "source_lang": {"type": "string"},
                "target_lang": {"type": "string"}
            },
            "required": ["text", "target_lang"]
        }
    },
    "nlp.sentiment": {
        "description": "Analyze sentiment of text",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"}
            },
            "required": ["text"]
        }
    },
    "nlp.entities": {
        "description": "Extract named entities from text",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"}
            },
            "required": ["text"]
        }
    }
}


def get_tool_schema(tool_name: str) -> dict:
    """Get schema for a specific tool"""
    return TOOL_REGISTRY.get(tool_name, {})


def list_tools() -> list:
    """List all available tools"""
    return list(TOOL_REGISTRY.keys())


def validate_tool_params(tool_name: str, params: dict) -> bool:
    """Validate params against tool schema"""
    schema = get_tool_schema(tool_name)
    if not schema:
        return False
    
    required = schema.get("input_schema", {}).get("required", [])
    return all(req in params for req in required)
