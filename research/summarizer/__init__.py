"""
Summarization service manager with fallback support.
"""
from typing import Optional, List
import logging
from django.conf import settings
from .openrouter import OpenRouterSummarizer
from .google_ai import GoogleAISummarizer
from .huggingface import HuggingFaceSummarizer

logger = logging.getLogger(__name__)


class SummarizerManager:
    """
    Manages multiple summarization services with fallback logic.
    """
    
    def __init__(self):
        self.summarizers = self._initialize_summarizers()
    
    def _initialize_summarizers(self) -> List:
        """Initialize available summarizers based on API keys."""
        summarizers = []
        
        # OpenRouter
        if hasattr(settings, 'OPENROUTER_API_KEY') and settings.OPENROUTER_API_KEY:
            summarizers.append(OpenRouterSummarizer(settings.OPENROUTER_API_KEY))
        
        # Google AI Studio
        if hasattr(settings, 'GOOGLE_AI_API_KEY') and settings.GOOGLE_AI_API_KEY:
            summarizers.append(GoogleAISummarizer(settings.GOOGLE_AI_API_KEY))
        
        # HuggingFace
        if hasattr(settings, 'HUGGINGFACE_API_KEY') and settings.HUGGINGFACE_API_KEY:
            summarizers.append(HuggingFaceSummarizer(settings.HUGGINGFACE_API_KEY))
        
        logger.info(f"Initialized {len(summarizers)} summarization services")
        return summarizers
    
    def summarize(self, text: str, max_sentences: int = 2) -> str:
        """
        Attempt to summarize text using available services with fallback.
        
        Args:
            text: Text to summarize
            max_sentences: Maximum number of sentences in summary
            
        Returns:
            Summary text or fallback message
        """
        if not text or not text.strip():
            return "No abstract available"
        
        if not self.summarizers:
            logger.warning("No summarization services available")
            return "Summary not available"
        
        # Try each summarizer in order
        for summarizer in self.summarizers:
            if not summarizer.is_available():
                continue
                
            try:
                summary = summarizer.summarize(text, max_sentences)
                if summary:
                    logger.info(f"Successfully summarized using {summarizer.get_service_name()}")
                    return summary
            except Exception as e:
                logger.error(f"Summarizer {summarizer.get_service_name()} failed: {e}")
                continue
        
        # If all summarizers fail, return fallback message
        logger.warning("All summarization services failed")
        return "Summary not available"
    
    def get_available_services(self) -> List[str]:
        """Get list of available summarization services."""
        return [s.get_service_name() for s in self.summarizers if s.is_available()]


# Global summarizer instance
summarizer_manager = SummarizerManager()