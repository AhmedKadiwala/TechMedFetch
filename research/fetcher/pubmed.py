"""
PubMed API integration for medical research papers.
"""
import xml.etree.ElementTree as ET
from typing import List, Dict, Any
import logging
from .base import BaseFetcher

logger = logging.getLogger(__name__)


class PubMedFetcher(BaseFetcher):
    """
    Fetcher for PubMed medical research database.
    """
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    
    def get_source_name(self) -> str:
        return "pubmed"
    
    def search(self, query: str, date_from: str, date_to: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Search PubMed for medical research papers.
        """
        try:
            # Step 1: Search for paper IDs
            search_url = f"{self.BASE_URL}/esearch.fcgi"
            search_params = {
                'db': 'pubmed',
                'term': query,
                'retmax': min(max_results, self.max_results),
                'datetype': 'pdat',
                'mindate': date_from.replace('-', '/'),
                'maxdate': date_to.replace('-', '/'),
                'retmode': 'xml'
            }
            
            logger.info(f"PubMed search: {query} from {date_from} to {date_to}")
            
            search_response = self.session.get(search_url, params=search_params, timeout=self.timeout)
            search_response.raise_for_status()
            self._log_request(search_url)
            
            # Parse search results to get PMIDs
            pmids = self._parse_search_results(search_response.text)
            
            if not pmids:
                logger.info("No PubMed results found")
                return []
            
            # Step 2: Fetch detailed information for each paper
            return self._fetch_paper_details(pmids)
            
        except Exception as e:
            self._handle_request_error(e, search_url if 'search_url' in locals() else 'PubMed API')
            return []
    
    def _parse_search_results(self, xml_content: str) -> List[str]:
        """Parse search results XML to extract PMIDs."""
        try:
            root = ET.fromstring(xml_content)
            pmids = []
            
            for id_elem in root.findall('.//Id'):
                pmids.append(id_elem.text)
            
            logger.info(f"Found {len(pmids)} PubMed papers")
            return pmids
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse PubMed search XML: {e}")
            return []
    
    def _fetch_paper_details(self, pmids: List[str]) -> List[Dict[str, Any]]:
        """Fetch detailed information for papers by PMID."""
        if not pmids:
            return []
        
        try:
            # Use efetch to get detailed paper information
            fetch_url = f"{self.BASE_URL}/efetch.fcgi"
            fetch_params = {
                'db': 'pubmed',
                'id': ','.join(pmids),
                'retmode': 'xml',
                'rettype': 'abstract'
            }
            
            response = self.session.get(fetch_url, params=fetch_params, timeout=self.timeout)
            response.raise_for_status()
            self._log_request(fetch_url)
            
            return self._parse_paper_details(response.text)
            
        except Exception as e:
            self._handle_request_error(e, fetch_url if 'fetch_url' in locals() else 'PubMed efetch')
            return []
    
    def _parse_paper_details(self, xml_content: str) -> List[Dict[str, Any]]:
        """Parse detailed paper information from XML."""
        papers = []
        
        try:
            root = ET.fromstring(xml_content)
            
            for article in root.findall('.//PubmedArticle'):
                paper = self._extract_paper_info(article)
                if paper:
                    papers.append(paper)
            
            logger.info(f"Successfully parsed {len(papers)} PubMed papers")
            return papers
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse PubMed details XML: {e}")
            return []
    
    def _extract_paper_info(self, article_elem) -> Dict[str, Any]:
        """Extract paper information from article XML element."""
        try:
            # Extract basic article information
            medline_citation = article_elem.find('.//MedlineCitation')
            article = medline_citation.find('.//Article')
            
            # Title
            title_elem = article.find('.//ArticleTitle')
            title = title_elem.text if title_elem is not None else "No title available"
            
            # Authors
            authors = self._extract_authors(article)
            
            # Year
            year = self._extract_year(medline_citation)
            
            # Journal
            journal_elem = article.find('.//Journal/Title')
            journal = journal_elem.text if journal_elem is not None else ""
            
            # Abstract
            abstract = self._extract_abstract(article)
            
            # DOI
            doi = self._extract_doi(article)
            
            # PMID
            pmid_elem = medline_citation.find('.//PMID')
            pmid = pmid_elem.text if pmid_elem is not None else ""
            
            # URL
            url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else ""
            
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
            logger.error(f"Failed to extract paper info: {e}")
            return None
    
    def _extract_authors(self, article_elem) -> List[str]:
        """Extract author names from article element."""
        authors = []
        
        for author in article_elem.findall('.//Author'):
            last_name = author.find('LastName')
            first_name = author.find('ForeName')
            
            if last_name is not None:
                if first_name is not None:
                    authors.append(f"{last_name.text}, {first_name.text}")
                else:
                    authors.append(last_name.text)
        
        return authors
    
    def _extract_year(self, medline_citation) -> int:
        """Extract publication year."""
        year_elem = medline_citation.find('.//PubDate/Year')
        if year_elem is not None:
            try:
                return int(year_elem.text)
            except ValueError:
                pass
        
        # Try alternative format
        medline_date = medline_citation.find('.//DateCompleted/Year')
        if medline_date is not None:
            try:
                return int(medline_date.text)
            except ValueError:
                pass
        
        return 2000  # Default fallback year
    
    def _extract_abstract(self, article_elem) -> str:
        """Extract abstract text."""
        abstract_texts = []
        
        for abstract in article_elem.findall('.//AbstractText'):
            if abstract.text:
                label = abstract.get('Label', '')
                text = abstract.text
                
                if label:
                    abstract_texts.append(f"{label}: {text}")
                else:
                    abstract_texts.append(text)
        
        return " ".join(abstract_texts)
    
    def _extract_doi(self, article_elem) -> str:
        """Extract DOI if available."""
        doi_elem = article_elem.find('.//ArticleId[@IdType="doi"]')
        return doi_elem.text if doi_elem is not None else ""