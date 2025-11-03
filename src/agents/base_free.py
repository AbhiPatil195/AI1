"""Base agent with FREE LLM support (Ollama, Groq, Gemini, HuggingFace)"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from loguru import logger
from dotenv import load_dotenv
import os
import httpx

load_dotenv()


class FreeLLMClient:
    """Client that supports multiple FREE LLM providers"""
    
    def __init__(self):
        self.use_ollama = os.getenv("USE_OLLAMA", "false").lower() == "true"
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.google_key = os.getenv("GOOGLE_API_KEY")
        self.hf_token = os.getenv("HUGGINGFACE_TOKEN")
        
        # Select provider
        if self.use_ollama:
            self.provider = "ollama"
            self.model = os.getenv("OLLAMA_MODEL", "llama3.2")
            self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            logger.info(f"Using Ollama (FREE, Local): {self.model}")
        elif self.groq_key:
            self.provider = "groq"
            self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
            logger.info(f"Using Groq (FREE Tier): {self.model}")
        elif self.google_key:
            self.provider = "google"
            self.model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
            logger.info(f"Using Google Gemini (FREE): {self.model}")
        elif self.hf_token:
            self.provider = "huggingface"
            self.model = os.getenv("HF_MODEL", "meta-llama/Llama-3.2-3B-Instruct")
            logger.info(f"Using HuggingFace (FREE): {self.model}")
        else:
            logger.warning("No FREE LLM configured. Please set up one of:")
            logger.warning("  1. Ollama (recommended, local)")
            logger.warning("  2. Groq (fast, cloud)")
            logger.warning("  3. Google Gemini")
            logger.warning("  4. HuggingFace")
            self.provider = None
    
    async def chat_completion(self, messages: List[Dict], temperature: float = 0.7) -> str:
        """Universal chat completion across FREE providers"""
        
        if self.provider == "ollama":
            return await self._ollama_completion(messages, temperature)
        elif self.provider == "groq":
            return await self._groq_completion(messages, temperature)
        elif self.provider == "google":
            return await self._google_completion(messages, temperature)
        elif self.provider == "huggingface":
            return await self._hf_completion(messages, temperature)
        else:
            raise ValueError("No FREE LLM provider configured")
    
    async def _ollama_completion(self, messages: List[Dict], temperature: float) -> str:
        """Ollama API (Local, 100% FREE)"""
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {"temperature": temperature}
                }
            )
            result = response.json()
            return result["message"]["content"]
    
    async def _groq_completion(self, messages: List[Dict], temperature: float) -> str:
        """Groq API (FREE Tier - Very Fast)"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.groq_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature
                }
            )
            result = response.json()
            return result["choices"][0]["message"]["content"]
    
    async def _google_completion(self, messages: List[Dict], temperature: float) -> str:
        """Google Gemini API (FREE Tier)"""
        # Convert messages to Gemini format
        prompt = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1/models/{self.model}:generateContent?key={self.google_key}",
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": temperature}
                }
            )
            result = response.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]
    
    async def _hf_completion(self, messages: List[Dict], temperature: float) -> str:
        """HuggingFace Inference API (FREE)"""
        prompt = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"https://api-inference.huggingface.co/models/{self.model}",
                headers={"Authorization": f"Bearer {self.hf_token}"},
                json={
                    "inputs": prompt,
                    "parameters": {"temperature": temperature, "max_new_tokens": 500}
                }
            )
            result = response.json()
            return result[0]["generated_text"]


class BaseAgentFree(ABC):
    """Base agent class using FREE LLMs"""
    
    def __init__(self, scratchpad, provenance_store, model: Optional[str] = None):
        self.scratchpad = scratchpad
        self.provenance_store = provenance_store
        self.llm_client = FreeLLMClient()
        self.name = self.__class__.__name__
    
    async def log_decision(self, decision_type: str, details: Dict):
        """Log agent decision"""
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
        """Call FREE LLM"""
        try:
            response = await self.llm_client.chat_completion(messages, temperature)
            
            await self.log_decision(
                decision_type="llm_call",
                details={
                    "provider": self.llm_client.provider,
                    "model": self.llm_client.model,
                    "messages": messages,
                    "response": response[:200]
                }
            )
            
            return response
            
        except Exception as e:
            logger.error(f"FREE LLM call failed: {str(e)}")
            raise
    
    @abstractmethod
    async def execute(self, *args, **kwargs) -> Any:
        """Main execution method"""
        pass
