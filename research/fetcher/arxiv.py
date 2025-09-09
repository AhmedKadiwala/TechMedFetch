"""
arXiv API integration for technology and physics research papers.
"""
import feedparser
from typing import List, Dict, Any
import logging
import re
from datetime import datetime
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class ArXivFetcher(BaseFetcher):
    """
    Fetcher for arXiv preprint repository.
    """
    
    BASE_URL = "http://export.arxiv.org/api/query"
    
    def get_source_name(self) -> str:
        return "arxiv"
    
    def search(self, query: str, date_from: str, date_to: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Search arXiv for research papers.
        """
        try:
            # Construct arXiv search query
            search_query = self._build_arxiv_query(query, date_from, date_to)
            
            params = {
                'search_query': search_query,
                'start': 0,
                'max_results': min(max_results, self.max_results),
                'sortBy': 'submittedDate',
                'sortOrder': 'descending'
            }
            
            logger.info(f"arXiv search: {search_query}")
            
            response = self.session.get(self.BASE_URL, params=params, timeout=self.timeout)
            response.raise_for_status()
            self._log_request(self.BASE_URL)
            
            return self._parse_arxiv_results(response.text)
            
        except Exception as e:
            self._handle_request_error(e, self.BASE_URL)
            return []
    
    def _build_arxiv_query(self, query: str, date_from: str, date_to: str) -> str:
        """Build arXiv-specific search query with date filters."""
        # Convert dates to arXiv format (YYYYMMDD)
        date_from_arxiv = date_from.replace('-', '')
        date_to_arxiv = date_to.replace('-', '')
        
        # Build query with date range
        search_query = f'all:{query} AND submittedDate:[{date_from_arxiv}* TO {date_to_arxiv}*]'
        
        return search_query
    
    def _parse_arxiv_results(self, xml_content: str) -> List[Dict[str, Any]]:
        """Parse arXiv Atom feed results."""
        papers = []
        
        try:
            feed = feedparser.parse(xml_content)
            
            for entry in feed.entries:
                paper = self._extract_arxiv_paper(entry)
                if paper:
                    papers.append(paper)
            
            logger.info(f"Successfully parsed {len(papers)} arXiv papers")
            return papers
            
        except Exception as e:
            logger.error(f"Failed to parse arXiv results: {e}")
            return []
    
    def _extract_arxiv_paper(self, entry) -> Dict[str, Any]:
        """Extract paper information from arXiv entry."""
        try:
            # Title
            title = entry.get('title', 'No title available').replace('\n', ' ').strip()
            
            # Authors
            authors = self._extract_arxiv_authors(entry.get('authors', []))
            
            # Year
            year = self._extract_arxiv_year(entry)
            
            # Abstract
            abstract = entry.get('summary', '').replace('\n', ' ').strip()
            
            # arXiv ID and DOI
            arxiv_id = self._extract_arxiv_id(entry)
            doi = self._extract_arxiv_doi(entry)
            
            # URL
            url = entry.get('link', '')
            
            # Journal (if published)
            journal = self._extract_arxiv_journal(entry)
            
            return {
                'title': self._clean_text(title),
                'authors': self._normalize_authors(authors),
                'year': year,
                'journal': journal or 'arXiv preprint',
                'abstract': self._clean_text(abstract),
                'doi': doi,
                'url': url,
                'source': self.get_source_name()
            }
            
        except Exception as e:
            logger.error(f"Failed to extract arXiv paper info: {e}")
            return None
    
    def _extract_arxiv_authors(self, authors: List) -> List[str]:
        """Extract author names from arXiv entry."""
        author_names = []
        
        for author in authors:
            if hasattr(author, 'name'):
                author_names.append(author.name)
            elif isinstance(author, dict):
                author_names.append(author.get('name', ''))
            else:
                author_names.append(str(author))
        
        return [name for name in author_names if name]
    
    def _extract_arxiv_year(self, entry) -> int:
        """Extract publication year from arXiv entry."""
        try:
            # Try published date first
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                return entry.published_parsed.tm_year
            
            # Try updated date
            if hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                return entry.updated_parsed.tm_year
            
            # Try parsing from string
            if hasattr(entry, 'published'):
                date_match = re.search(r'(\d{4})', entry.published)
                if date_match:
                    return int(date_match.group(1))
            
        except (ValueError, AttributeError):
            pass
        
        return 2000  # Default fallback
    
    def _extract_arxiv_id(self, entry) -> str:
        """Extract arXiv ID from entry."""
        if hasattr(entry, 'id'):
            # Extract ID from URL like http://arxiv.org/abs/1234.5678v1
            match = re.search(r'abs/(\d+\.\d+)', entry.id)
            if match:
                return match.group(1)
        return ""
    
    def _extract_arxiv_doi(self, entry) -> str:
        """Extract DOI from arXiv entry if available."""
        if hasattr(entry, 'arxiv_doi'):
            return entry.arxiv_doi
        
        # Check in links
        for link in getattr(entry, 'links', []):
            if link.get('type') == 'text/html' and 'doi.org' in link.get('href', ''):
                doi_match = re.search(r'doi\.org/(.+)', link['href'])
                if doi_match:
                    return doi_match.group(1)
        
        return ""
    
    def _extract_arxiv_journal(self, entry) -> str:
        """Extract journal information if paper was published."""
        if hasattr(entry, 'arxiv_journal_ref'):
            return entry.arxiv_journal_ref
        
        return ""