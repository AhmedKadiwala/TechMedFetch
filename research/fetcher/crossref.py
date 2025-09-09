"""
CrossRef API integration for multi-disciplinary research papers.
"""
from typing import List, Dict, Any
import logging
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class CrossRefFetcher(BaseFetcher):
    """
    Fetcher for CrossRef multi-disciplinary research database.
    """
    
    BASE_URL = "https://api.crossref.org/works"
    
    def get_source_name(self) -> str:
        return "crossref"
    
    def search(self, query: str, date_from: str, date_to: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Search CrossRef for research papers across disciplines.
        """
        try:
            params = {
                'query': query,
                'filter': f'from-pub-date:{date_from},until-pub-date:{date_to}',
                'rows': min(max_results, self.max_results),
                'sort': 'published',
                'order': 'desc'
            }
            
            logger.info(f"CrossRef search: {query} from {date_from} to {date_to}")
            
            response = self.session.get(self.BASE_URL, params=params, timeout=self.timeout)
            response.raise_for_status()
            self._log_request(self.BASE_URL)
            
            data = response.json()
            return self._parse_crossref_results(data)
            
        except Exception as e:
            self._handle_request_error(e, self.BASE_URL)
            return []
    
    def _parse_crossref_results(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Parse CrossRef API response."""
        papers = []
        
        try:
            items = data.get('message', {}).get('items', [])
            
            for item in items:
                paper = self._extract_crossref_paper(item)
                if paper:
                    papers.append(paper)
            
            logger.info(f"Successfully parsed {len(papers)} CrossRef papers")
            return papers
            
        except Exception as e:
            logger.error(f"Failed to parse CrossRef results: {e}")
            return []
    
    def _extract_crossref_paper(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Extract paper information from CrossRef item."""
        try:
            # Title
            title = ""
            if 'title' in item and item['title']:
                title = item['title'][0]
            
            # Authors
            authors = self._extract_crossref_authors(item.get('author', []))
            
            # Year
            year = self._extract_crossref_year(item)
            
            # Journal
            journal = ""
            if 'container-title' in item and item['container-title']:
                journal = item['container-title'][0]
            
            # DOI
            doi = item.get('DOI', '')
            
            # URL
            url = item.get('URL', '')
            if not url and doi:
                url = f"https://doi.org/{doi}"
            
            # Abstract (CrossRef sometimes has abstracts)
            abstract = item.get('abstract', '')
            
            return {
                'title': self._clean_text(title),
                'authors': self._normalize_authors(authors),
                'year': year,
                'journal': self._clean_text(journal),
                'abstract': self._clean_text(abstract),
                'doi': doi,
                'url': url,
                'source': self.get_source_name()
            }
            
        except Exception as e:
            logger.error(f"Failed to extract CrossRef paper info: {e}")
            return None
    
    def _extract_crossref_authors(self, authors: List[Dict]) -> List[str]:
        """Extract author names from CrossRef format."""
        author_names = []
        
        for author in authors:
            given = author.get('given', '')
            family = author.get('family', '')
            
            if family:
                if given:
                    author_names.append(f"{family}, {given}")
                else:
                    author_names.append(family)
        
        return author_names
    
    def _extract_crossref_year(self, item: Dict[str, Any]) -> int:
        """Extract publication year from CrossRef item."""
        # Try published-print date first
        if 'published-print' in item:
            date_parts = item['published-print'].get('date-parts', [[]])
            if date_parts and date_parts[0]:
                return int(date_parts[0][0])
        
        # Try published-online date
        if 'published-online' in item:
            date_parts = item['published-online'].get('date-parts', [[]])
            if date_parts and date_parts[0]:
                return int(date_parts[0][0])
        
        # Try created date
        if 'created' in item:
            date_parts = item['created'].get('date-parts', [[]])
            if date_parts and date_parts[0]:
                return int(date_parts[0][0])
        
        return 2000  # Default fallback
