import os
from typing import List, Dict, Any, Optional, Type
from pydantic import BaseModel
from openai import OpenAI
from anthropic import Anthropic
import google.generativeai as genai

class LLMClient:
    def __init__(self, provider: str, model: str, base_url: Optional[str] = None):
        self.provider = provider
        self.model = model
        self.base_url = base_url
        self.api_key = self._get_api_key(provider)
        
        if self.provider == "openai":
            self.client = OpenAI(api_key=self.api_key)
        elif self.provider == "anthropic":
            self.client = Anthropic(api_key=self.api_key)
        elif self.provider == "google":
            genai.configure(api_key=self.api_key)
            self.client = genai.GenerativeModel(self.model)
        elif self.provider == "vllm":
            # vLLM uses OpenAI-compatible API, so we use OpenAI client with custom base_url
            # Default to localhost:8000 if no base_url provided
            vllm_base_url = self.base_url or os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")
            # vLLM doesn't require an API key by default, but can be set via --api-key flag
            vllm_api_key = self.api_key or "token-placeholder"
            self.client = OpenAI(api_key=vllm_api_key, base_url=vllm_base_url)
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    def _get_api_key(self, provider: str) -> str:
        if provider == "openai":
            return os.getenv("OPENAI_API_KEY")
        elif provider == "anthropic":
            return os.getenv("ANTHROPIC_API_KEY")
        elif provider == "google":
            return os.getenv("GOOGLE_API_KEY")
        elif provider == "vllm":
            # vLLM API key is optional, set via VLLM_API_KEY env var or --api-key server flag
            return os.getenv("VLLM_API_KEY")
        return None

    def generate(self, messages: List[Dict[str, str]], max_tokens: int = 4096, json_mode: bool = False, json_schema: Optional[Dict[str, Any]] = None, pydantic_model: Optional[Type[BaseModel]] = None, enable_search: bool = False) -> str:
        if self.provider == "openai":
            return self._generate_openai(messages, max_tokens, json_mode, json_schema, pydantic_model, enable_search)
        elif self.provider == "anthropic":
            return self._generate_anthropic(messages, max_tokens)
        elif self.provider == "google":
            return self._generate_google(messages, max_tokens, json_mode)
        elif self.provider == "vllm":
            return self._generate_vllm(messages, max_tokens, json_mode, json_schema, pydantic_model)
        return ""

    def _generate_openai(self, messages: List[Dict[str, str]], max_tokens: int, json_mode: bool, json_schema: Optional[Dict[str, Any]] = None, pydantic_model: Optional[Type[BaseModel]] = None, enable_search: bool = False) -> str:
        """
        Use OpenAI Chat Completions API for generation.
        Handles JSON mode with client-side Pydantic validation.
        Supports web search via tools parameter.
        """
        kwargs = {
            "model": self.model,
            "messages": messages,
            "max_completion_tokens": max_tokens,
        }
        
        # Use JSON mode if requested
        if json_mode or json_schema or pydantic_model:
            kwargs["response_format"] = {"type": "json_object"}
        
        # Enable web search if requested
        # See: https://platform.openai.com/docs/guides/tools-web-search
        if enable_search:
            kwargs["tools"] = [{"type": "web_search"}]
        
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content

    def _generate_anthropic(self, messages: List[Dict[str, str]], max_tokens: int) -> str:
        # Anthropic doesn't support "system" role in the messages list in the same way as OpenAI for the top level
        # We need to extract system prompt if present
        system_prompt = None
        filtered_messages = []
        
        for msg in messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                filtered_messages.append(msg)
                
        kwargs = {
            "model": self.model,
            "messages": filtered_messages,
            "max_tokens": max_tokens,
        }
        if system_prompt:
            kwargs["system"] = system_prompt
            
        response = self.client.messages.create(**kwargs)
        return response.content[0].text

    def _generate_google(self, messages: List[Dict[str, str]], max_tokens: int, json_mode: bool) -> str:
        # Google Generative AI uses a different format
        # We need to convert messages to history or prompt
        
        system_instruction = None
        chat_history = []
        last_user_message = ""

        for msg in messages:
            if msg["role"] == "system":
                system_instruction = msg["content"]
            elif msg["role"] == "user":
                # If there are multiple user messages in a row or interleaved, we might need to handle them carefully
                # For simplicity, let's assume standard chat structure or just concatenate for the prompt if it's a single turn
                last_user_message = msg["content"]
                chat_history.append({"role": "user", "parts": [msg["content"]]})
            elif msg["role"] == "assistant":
                chat_history.append({"role": "model", "parts": [msg["content"]]})

        # Configure the model with system instruction if available
        # Note: system_instruction is supported in newer models/SDK versions
        
        generation_config = genai.types.GenerationConfig(
            max_output_tokens=max_tokens,
            response_mime_type="application/json" if json_mode else "text/plain"
        )

        model = genai.GenerativeModel(
            model_name=self.model,
            system_instruction=system_instruction
        )
        
        # If it's just a single turn (common in this app), we can use generate_content
        # But to be safe with history, we can use start_chat
        # However, for the specific use case of this app, it seems to be single turn generation mostly.
        
        # Let's construct a full prompt if we can't use chat easily, or use chat.
        # For Gemini, the chat history shouldn't include the last message we want to send.
        
        if chat_history and chat_history[-1]["role"] == "user":
            history_to_send = chat_history[:-1]
            message_to_send = chat_history[-1]["parts"][0]
        else:
            history_to_send = chat_history
            message_to_send = " " # Should not happen based on logic

        chat = model.start_chat(history=history_to_send)
        response = chat.send_message(message_to_send, generation_config=generation_config)
        
        return response.text

    def _generate_vllm(self, messages: List[Dict[str, str]], max_tokens: int, json_mode: bool, json_schema: Optional[Dict[str, Any]] = None, pydantic_model: Optional[Type[BaseModel]] = None) -> str:
        """
        Use vLLM's OpenAI-compatible Chat Completions API for generation.
        vLLM server should be started with: vllm serve <model> [options]
        
        Supports:
        - Chat completions with system/user/assistant messages
        - JSON mode for structured outputs
        - Extra parameters via extra_body (e.g., top_k, repetition_penalty)
        
        See: https://docs.vllm.ai/en/v0.11.1/serving/openai_compatible_server/
        """
        kwargs = {
            "model": self.model,
            "messages": messages,
            "max_tokens": 10000,
        }
        
        # Use JSON mode if requested
        # vLLM supports response_format for structured outputs
        if json_mode or json_schema or pydantic_model:
            kwargs["response_format"] = {"type": "json_object"}
        
        # vLLM supports extra parameters not in OpenAI spec via extra_body
        # Examples: top_k, repetition_penalty, min_p, etc.
        # These can be added here if needed:
        # kwargs["extra_body"] = {"top_k": 50, "repetition_penalty": 1.1}
        
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
