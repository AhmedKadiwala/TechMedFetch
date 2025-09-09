"""
Abstract base class for research paper fetchers.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
import logging
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from django.conf import settings

logger = logging.getLogger(__name__)


class BaseFetcher(ABC):
    """
    Abstract base class for all research paper fetchers.
    """
    
    def __init__(self):
        self.session = self._create_session()
        self.timeout = settings.TECHMEDFETCH['REQUEST_TIMEOUT']
        self.max_results = settings.TECHMEDFETCH['MAX_RESULTS_PER_SOURCE']
    
    def _create_session(self) -> requests.Session:
        """Create requests session with retry strategy."""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=settings.TECHMEDFETCH['RETRY_ATTEMPTS'],
            backoff_factor=settings.TECHMEDFETCH['RETRY_DELAY'],
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    @abstractmethod
    def search(self, query: str, date_from: str, date_to: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Search for research papers.
        
        Args:
            query: Search query string
            date_from: Start date (YYYY-MM-DD format)
            date_to: End date (YYYY-MM-DD format)
            max_results: Maximum number of results to return
            
        Returns:
            List of dictionaries containing paper metadata
        """
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Return the name of this data source."""
        pass
    
    def _log_request(self, url: str, success: bool = True):
        """Log API request for monitoring."""
        from research.models import APIUsageLog
        try:
            APIUsageLog.log_request(
                api_name=self.get_source_name(),
                endpoint=url,
                success=success
            )
        except Exception as e:
            logger.error(f"Failed to log API usage: {e}")
    
    def _handle_request_error(self, error: Exception, url: str) -> None:
        """Handle and log request errors."""
        logger.error(f"Request failed for {self.get_source_name()} - URL: {url}, Error: {error}")
        self._log_request(url, success=False)
    
    def _normalize_authors(self, authors: List[str]) -> str:
        """Normalize author names for consistent formatting."""
        if not authors:
            return "Unknown"
        
        # Limit to first 5 authors to avoid overly long strings
        if len(authors) > 5:
            return ", ".join(authors[:5]) + " et al."
        
        return ", ".join(authors)
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text content."""
        if not text:
            return ""
        
        # Remove excessive whitespace and newlines
        cleaned = " ".join(text.split())
        
        # Truncate if too long
        if len(cleaned) > 5000:
            cleaned = cleaned[:5000] + "..."
        
        return cleaned