"""
OpenRouter API integration for free LLM summarization.
"""
import requests
import json
import time
from typing import Optional
import logging
from .base import BaseSummarizer

logger = logging.getLogger(__name__)


class OpenRouterSummarizer(BaseSummarizer):
    """
    Summarizer using OpenRouter free model variants.
    """
    
    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
    FREE_MODELS = [
        "google/gemma-2-9b-it:free",
        "meta-llama/llama-3.1-8b-instruct:free",
        "microsoft/phi-3-mini-128k-instruct:free",
        "huggingface/zephyr-7b-beta:free"
    ]
    
    def __init__(self, api_key: str = None):
        super().__init__(api_key)
        self.current_model_index = 0
        self.last_request_time = 0
        self.min_request_interval = 3  # Seconds between requests to respect rate limits
    
    def get_service_name(self) -> str:
        return "openrouter"
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    def summarize(self, text: str, max_sentences: int = 2) -> Optional[str]:
        """Summarize text using OpenRouter free models."""
        if not self.is_available():
            logger.warning("OpenRouter API key not available")
            return None
        
        cleaned_text = self._clean_input_text(text)
        if not cleaned_text:
            return None
        
        # Rate limiting
        self._respect_rate_limit()
        
        for attempt in range(self.max_retries):
            try:
                model = self.FREE_MODELS[self.current_model_index]
                summary = self._make_request(cleaned_text, max_sentences, model)
                
                if summary and self._validate_summary(summary, cleaned_text):
                    return summary
                else:
                    # Try next model
                    self._rotate_model()
                    
            except Exception as e:
                logger.error(f"OpenRouter summarization attempt {attempt + 1} failed: {e}")
                self._rotate_model()
                
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
        
        return None
    
    def _make_request(self, text: str, max_sentences: int, model: str) -> Optional[str]:
        """Make API request to OpenRouter."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://techmedfetch.local",
            "X-Title": "TechMedFetch Research Summarizer"
        }
        
        prompt = f"""Please summarize the following research abstract in exactly {max_sentences} clear, concise sentence{'s' if max_sentences > 1 else ''}. Focus on the main findings and significance:

{text}

Summary:"""
        
        data = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 150,
            "temperature": 0.3
        }
        
        response = requests.post(
            self.BASE_URL,
            headers=headers,
            json=data,
            timeout=30
        )
        
        self.last_request_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and result['choices']:
                summary = result['choices'][0]['message']['content'].strip()
                logger.info(f"OpenRouter summarization successful with model {model}")
                return summary
        else:
            logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
            
        return None
    
    def _respect_rate_limit(self):
        """Ensure we don't exceed rate limits."""
        time_since_last = time.time() - self.last_request_time
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            time.sleep(sleep_time)
    
    def _rotate_model(self):
        """Rotate to next available model."""
        self.current_model_index = (self.current_model_index + 1) % len(self.FREE_MODELS)
