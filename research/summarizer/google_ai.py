"""
Google AI Studio integration for free summarization.
"""
import requests
import json
import time
from typing import Optional
import logging
from .base import BaseSummarizer

logger = logging.getLogger(__name__)


class GoogleAISummarizer(BaseSummarizer):
    """
    Summarizer using Google AI Studio free tier.
    """
    
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"
    
    def __init__(self, api_key: str = None):
        super().__init__(api_key)
        self.last_request_time = 0
        self.min_request_interval = 2  # Seconds between requests
    
    def get_service_name(self) -> str:
        return "google_ai"
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    def summarize(self, text: str, max_sentences: int = 2) -> Optional[str]:
        """Summarize text using Google AI Studio."""
        if not self.is_available():
            logger.warning("Google AI API key not available")
            return None
        
        cleaned_text = self._clean_input_text(text)
        if not cleaned_text:
            return None
        
        # Rate limiting
        self._respect_rate_limit()
        
        for attempt in range(self.max_retries):
            try:
                summary = self._make_request(cleaned_text, max_sentences)
                
                if summary and self._validate_summary(summary, cleaned_text):
                    return summary
                    
            except Exception as e:
                logger.error(f"Google AI summarization attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
        
        return None
    
    def _make_request(self, text: str, max_sentences: int) -> Optional[str]:
        """Make API request to Google AI Studio."""
        url = f"{self.BASE_URL}?key={self.api_key}"
        
        prompt = f"""Summarize the following research abstract in exactly {max_sentences} sentence{'s' if max_sentences > 1 else ''}. Be concise and focus on key findings:

{text}"""
        
        data = {
            "contents": [{
                "parts": [{
                    "text": prompt
                }]
            }],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 150
            }
        }
        
        response = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            json=data,
            timeout=30
        )
        
        self.last_request_time = time.time()
        
        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result and result['candidates']:
                candidate = result['candidates'][0]
                if 'content' in candidate and 'parts' in candidate['content']:
                    summary = candidate['content']['parts'][0]['text'].strip()
                    logger.info("Google AI summarization successful")
                    return summary
        else:
            logger.error(f"Google AI API error: {response.status_code} - {response.text}")
            
        return None
    
    def _respect_rate_limit(self):
        """Ensure we don't exceed rate limits."""
        time_since_last = time.time() - self.last_request_time
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            time.sleep(sleep_time)
