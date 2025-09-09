"""
Views for handling research paper search and results display.
"""
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import json
import logging
from datetime import datetime

from .models import SearchQuery, ResearchPaper
from .forms import SearchForm
from .fetcher.pubmed import PubMedFetcher
from .fetcher.crossref import CrossRefFetcher
from .fetcher.arxiv import ArXivFetcher
from .summarizer import summarizer_manager

logger = logging.getLogger(__name__)


def home(request):
    """Display the main search form."""
    form = SearchForm()
    return render(request, 'research/search.html', {'form': form})


@require_http_methods(["GET", "POST"])
def search_papers(request):
    """Handle paper search requests."""
    if request.method == 'GET':
        return home(request)
    
    form = SearchForm(request.POST)
    if not form.is_valid():
        return render(request, 'research/search.html', {'form': form})
    
    # Extract form data
    topic = form.cleaned_data['topic']
    date_from = form.cleaned_data['date_from']
    date_to = form.cleaned_data['date_to']
    max_results = form.cleaned_data['max_results']
    research_field = form.cleaned_data['research_field']
    
    logger.info(f"Search request: {topic} ({research_field}) from {date_from} to {date_to}")
    
    # Check cache first
    query_hash = SearchQuery.generate_hash(
        topic, date_from, date_to, max_results, research_field
    )
    
    cached_query = SearchQuery.objects.filter(
        query_hash=query_hash, is_active=True
    ).first()
    
    if cached_query and not cached_query.is_expired():
        logger.info(f"Using cached results for query: {query_hash}")
        papers = cached_query.researchpaper_set.filter(is_active=True).order_by('-year', 'title')
        return render(request, 'research/results.html', {
            'papers': papers,
            'search_query': cached_query,
            'from_cache': True
        })
    
    # Perform new search
    try:
        search_query = SearchQuery.objects.create(
            query_hash=query_hash,
            topic=topic,
            date_from=date_from,
            date_to=date_to,
            max_results=max_results,
            research_field=research_field
        )
        
        papers = fetch_and_process_papers(
            topic, date_from.strftime('%Y-%m-%d'), date_to.strftime('%Y-%m-%d'),
            max_results, research_field, search_query
        )
        
        messages.success(request, f"Found {len(papers)} research papers")
        
        return render(request, 'research/results.html', {
            'papers': papers,
            'search_query': search_query,
            'from_cache': False
        })
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        messages.error(request, "An error occurred during the search. Please try again.")
        return render(request, 'research/search.html', {'form': form})


def fetch_and_process_papers(
    topic: str, date_from: str, date_to: str, max_results: int, 
    research_field: str, search_query: SearchQuery
) -> list:
    """
    Fetch papers from multiple sources and process with summarization.
    """
    # Initialize fetchers based on research field
    fetchers = []
    
    if research_field in ['all', 'medicine']:
        fetchers.append(PubMedFetcher())
    
    if research_field in ['all', 'technology']:
        fetchers.append(CrossRefFetcher())
        fetchers.append(ArXivFetcher())
    
    if research_field == 'all':
        # Add all fetchers for comprehensive search
        if not any(isinstance(f, PubMedFetcher) for f in fetchers):
            fetchers.append(PubMedFetcher())
        if not any(isinstance(f, CrossRefFetcher) for f in fetchers):
            fetchers.append(CrossRefFetcher())
        if not any(isinstance(f, ArXivFetcher) for f in fetchers):
            fetchers.append(ArXivFetcher())
    
    # Calculate results per fetcher
    results_per_fetcher = max_results // len(fetchers) if fetchers else max_results
    
    all_papers = []
    
    # Fetch papers concurrently
    with ThreadPoolExecutor(max_workers=settings.TECHMEDFETCH['MAX_WORKERS']) as executor:
        future_to_fetcher = {
            executor.submit(
                fetcher.search, topic, date_from, date_to, results_per_fetcher
            ): fetcher for fetcher in fetchers
        }
        
        for future in as_completed(future_to_fetcher):
            fetcher = future_to_fetcher[future]
            try:
                papers = future.result()
                logger.info(f"Fetched {len(papers)} papers from {fetcher.get_source_name()}")
                all_papers.extend(papers)
            except Exception as e:
                logger.error(f"Fetcher {fetcher.get_source_name()} failed: {e}")
    
    # Process and save papers
    processed_papers = []
    
    for paper_data in all_papers:
        try:
            # Summarize abstract if available
            summary = "Summary not available"
            if paper_data.get('abstract'):
                summary = summarizer_manager.summarize(paper_data['abstract'])
            
            # Create ResearchPaper object
            paper = ResearchPaper.objects.create(
                search_query=search_query,
                source=paper_data['source'],
                title=paper_data['title'],
                authors=paper_data['authors'],
                year=paper_data['year'],
                doi=paper_data.get('doi', ''),
                abstract=paper_data.get('abstract', ''),
                summary=summary,
                url=paper_data.get('url', ''),
                journal=paper_data.get('journal', '')
            )
            
            processed_papers.append(paper)
            
        except Exception as e:
            logger.error(f"Failed to process paper: {e}")
            continue
    
    # Sort by year (newest first) and title
    processed_papers.sort(key=lambda p: (-p.year, p.title))
    
    logger.info(f"Successfully processed {len(processed_papers)} papers")
    return processed_papers


@require_http_methods(["GET"])
def export_results(request, query_id, format='csv'):
    """Export search results to CSV or JSON."""
    try:
        search_query = SearchQuery.objects.get(id=query_id, is_active=True)
        papers = search_query.researchpaper_set.filter(is_active=True).order_by('-year', 'title')
        
        if format.lower() == 'json':
            return export_json(papers, search_query)
        else:
            return export_csv(papers, search_query)
            
    except SearchQuery.DoesNotExist:
        return JsonResponse({'error': 'Search query not found'}, status=404)
    except Exception as e:
        logger.error(f"Export failed: {e}")
        return JsonResponse({'error': 'Export failed'}, status=500)


def export_csv(papers, search_query):
    """Export papers to  format."""
    response = HttpResponse(content_type='text/csv')
    filename = f"techmedfetch_{search_query.topic.replace(' ', '_')}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    writer = csv.writer(response)
    
    # Write header
    writer.writerow([
        'Title', 'Authors', 'Year', 'Journal', 'DOI', 'URL', 
        'Source', 'Abstract', 'Summary'
    ])
    
    # Write paper data
    for paper in papers:
        writer.writerow([
            paper.title,
            paper.authors,
            paper.year,
            paper.journal,
            paper.doi,
            paper.url,
            paper.get_source_display(),
            paper.abstract,
            paper.summary
        ])
    
    return response


def export_json(papers, search_query):
    """Export papers to JSON format."""
    data = {
        'search_query': {
            'topic': search_query.topic,
            'date_from': search_query.date_from.isoformat(),
            'date_to': search_query.date_to.isoformat(),
            'research_field': search_query.research_field,
            'created_at': search_query.created_at.isoformat()
        },
        'results_count': papers.count(),
        'papers': []
    }
    
    for paper in papers:
        data['papers'].append({
            'title': paper.title,
            'authors': paper.authors,
            'year': paper.year,
            'journal': paper.journal,
            'doi': paper.doi,
            'url': paper.url,
            'source': paper.get_source_display(),
            'abstract': paper.abstract,
            'summary': paper.summary
        })
    
    response = HttpResponse(
        json.dumps(data, indent=2),
        content_type='application/json'
    )
    
    filename = f"techmedfetch_{search_query.topic.replace(' ', '_')}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


@require_http_methods(["GET"])
def api_status(request):
    """API endpoint to check service status."""
    status_data = {
        'summarization_services': summarizer_manager.get_available_services(),
        'cache_stats': get_cache_stats(),
        'recent_searches': get_recent_searches_count()
    }
    
    return JsonResponse(status_data)


def get_cache_stats():
    """Get cache statistics."""
    from django.db.models import Count
    
    total_queries = SearchQuery.objects.filter(is_active=True).count()
    expired_queries = SearchQuery.objects.filter(is_active=True).exclude(
        updated_at__gte=timezone.now() - timezone.timedelta(
            days=settings.TECHMEDFETCH['CACHE_EXPIRY_DAYS']
        )
    ).count()
    
    return {
        'total_cached_queries': total_queries,
        'expired_queries': expired_queries,
        'active_queries': total_queries - expired_queries
    }


def get_recent_searches_count():
    """Get count of recent searches."""
    yesterday = timezone.now() - timezone.timedelta(days=1)
    return SearchQuery.objects.filter(
        created_at__gte=yesterday, is_active=True
    ).count()


@require_http_methods(["GET"])
def recent_searches(request):
    """Show last 50 search queries for all users."""
    searches = SearchQuery.objects.filter(is_active=True).order_by('-created_at')[:50]
    return render(request, 'research/recent_searches.html', {'searches': searches})