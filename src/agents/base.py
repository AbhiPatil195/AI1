"""Base agent class with common functionality"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from loguru import logger
import openai
from dotenv import load_dotenv
import os

load_dotenv()


class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, scratchpad, provenance_store, model: str = "gpt-4-turbo-preview"):
        self.scratchpad = scratchpad
        self.provenance_store = provenance_store
        self.model = model
        self.client = openai.AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.name = self.__class__.__name__
    
    async def log_decision(self, decision_type: str, details: Dict):
        """Log an agent decision to provenance store"""
        await self.provenance_store.log_agent_decision(
            agent=self.name,
            decision_type=decision_type,
            details=details
        )
    
    async def call_llm(
        self,
        messages: list,
        temperature: float = 0.7,
        response_format: Optional[Dict] = None
    ) -> str:
        """Call LLM with error handling and logging"""
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature
            }
            
            if response_format:
                kwargs["response_format"] = response_format
            
            response = await self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            
            # Log LLM call
            await self.log_decision(
                decision_type="llm_call",
                details={
                    "model": self.model,
                    "messages": messages,
                    "response": content,
                    "usage": response.usage.model_dump() if response.usage else None
                }
            )
            
            return content
            
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            raise
    
    @abstractmethod
    async def execute(self, *args, **kwargs) -> Any:
        """Main execution method - must be implemented by subclasses"""
        pass
