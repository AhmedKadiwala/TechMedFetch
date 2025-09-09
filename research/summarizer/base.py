"""
Abstract base class for text summarization services.
"""
from abc import ABC, abstractmethod
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class BaseSummarizer(ABC):
    """
    Abstract base class for all summarization services.
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.max_retries = 3
        self.retry_delay = 1
    
    @abstractmethod
    def summarize(self, text: str, max_sentences: int = 2) -> Optional[str]:
        """
        Summarize the given text.
        
        Args:
            text: Text to summarize
            max_sentences: Maximum number of sentences in summary
            
        Returns:
            Summarized text or None if failed
        """
        pass
    
    @abstractmethod
    def get_service_name(self) -> str:
        """Return the name of this summarization service."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the service is available (has API key, etc.)."""
        pass
    
    def _clean_input_text(self, text: str) -> str:
        """Clean and prepare text for summarization."""
        if not text:
            return ""
        
        # Remove excessive whitespace
        cleaned = " ".join(text.split())
        
        # Truncate very long abstracts to avoid API limits
        if len(cleaned) > 2000:
            cleaned = cleaned[:2000] + "..."
        
        return cleaned
    
    def _validate_summary(self, summary: str, original_text: str) -> bool:
        """Validate that the summary is reasonable."""
        if not summary or len(summary.strip()) < 10:
            return False
        
        # Summary shouldn't be longer than original (with some tolerance)
        if len(summary) > len(original_text) * 1.1:
            return False
        
        # Check for common error messages
        error_phrases = [
            "I cannot", "I can't", "Unable to", "Error", "Failed",
            "API key", "Rate limit", "Access denied"
        ]
        
        summary_lower = summary.lower()
        for phrase in error_phrases:
            if phrase.lower() in summary_lower:
                return False
        
        return True

