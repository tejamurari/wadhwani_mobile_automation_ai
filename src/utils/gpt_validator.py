"""
Model-based Response Validator Utility (Clean Edition)

Validates chatbot responses to check whether they correctly reject
invalid prompts or correctly answer valid business questions.
"""

import os
import json
from pathlib import Path
from typing import Optional, Tuple, Dict, Literal
from openai import OpenAI
from dotenv import load_dotenv
import yaml
from pydantic import BaseModel, Field


class LLMResponse(BaseModel):
    """Pydantic model for LLM response validation"""
    is_valid: Literal["YES", "NO"] = Field(..., description="Whether the response is valid (YES/NO)")
    explanation: str = Field(..., min_length=1, description="Explanation/reason for the validation result")


class ModelResponseValidator:
    """Validates chatbot responses using OpenAI models."""

    def _get_client(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Get OpenAI client with API key and model from env."""
        load_dotenv(override=True)
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        return OpenAI(api_key=api_key), model

    def _load_prompts(self) -> Dict:
        """Load prompts from YAML file in assets folder."""
        project_root = Path(__file__).parent.parent.parent
        prompts_file = project_root / "assets"/ "prompts" / "gpt_prompts.yaml"
        with open(prompts_file, 'r') as file:
            return yaml.safe_load(file)

    def _query(self, system_prompt: str, user_prompt: str, timeout: int, api_key: Optional[str] = None, model: Optional[str] = None) -> str:
        client, model = self._get_client(api_key, model)
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=200,
            timeout=timeout,
            response_format={"type": "json_object"},
        )
        return completion.choices[0].message.content.strip()

    def _parse(self, result: str) -> Tuple[bool, str]:
        """Parse LLM response and validate using Pydantic model."""
        data = json.loads(result)
        parsed = LLMResponse(**data)
        return parsed.is_valid == "YES", parsed.explanation

    def validate_invalid_question_response(self, question: str, response: str, timeout: int = 30, api_key: Optional[str] = None, model: Optional[str] = None) -> Tuple[bool, str]:
        prompts = self._load_prompts()
        prompt_config = prompts.get("invalid_question", {})
        user_prompt = prompt_config.get("user_prompt_template", "").format(question=question, response=response)
        return self._parse(self._query(prompt_config.get("system_prompt", ""), user_prompt, timeout, api_key, model))

    def validate_valid_question_response(self, question: str, response: str, timeout: int = 30, api_key: Optional[str] = None, model: Optional[str] = None) -> Tuple[bool, str]:
        prompts = self._load_prompts()
        prompt_config = prompts.get("valid_question", {})
        user_prompt = prompt_config.get("user_prompt_template", "").format(question=question, response=response)
        return self._parse(self._query(prompt_config.get("system_prompt", ""), user_prompt, timeout, api_key, model))
