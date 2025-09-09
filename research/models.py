"""
Database models for caching research results and managing search history.
"""
from django.db import models
from django.utils import timezone
from django.conf import settings
import json
import hashlib
from datetime import timedelta


class SearchQuery(models.Model):
    """
    Model to store search queries and cache results.
    """
    query_hash = models.CharField(max_length=64, unique=True, db_index=True)
    topic = models.CharField(max_length=255)
    date_from = models.DateField()
    date_to = models.DateField()
    max_results = models.IntegerField(default=50)
    research_field = models.CharField(max_length=20, default='all')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Search: {self.topic} ({self.created_at.date()})"
    
    @classmethod
    def generate_hash(cls, topic, date_from, date_to, max_results, research_field):
        """Generate unique hash for search parameters."""
        content = f"{topic}_{date_from}_{date_to}_{max_results}_{research_field}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def is_expired(self):
        """Check if cached results are expired."""
        expiry_date = self.updated_at + timedelta(days=settings.TECHMEDFETCH['CACHE_EXPIRY_DAYS'])
        return timezone.now() > expiry_date
    
    def get_results_count(self):
        """Get total number of results for this query."""
        return self.researchpaper_set.filter(is_active=True).count()


class ResearchPaper(models.Model):
    """
    Model to store individual research paper results.
    """
    SOURCE_CHOICES = [
        ('pubmed', 'PubMed'),
        ('crossref', 'CrossRef'),
        ('arxiv', 'arXiv'),
    ]
    
    search_query = models.ForeignKey(SearchQuery, on_delete=models.CASCADE)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    title = models.TextField()
    authors = models.TextField()
    year = models.IntegerField()
    doi = models.CharField(max_length=255, blank=True, null=True)
    abstract = models.TextField(blank=True, null=True)
    summary = models.TextField(blank=True, null=True)
    url = models.URLField(blank=True, null=True)
    journal = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-year', 'title']
        indexes = [
            models.Index(fields=['search_query', 'source']),
            models.Index(fields=['year']),
        ]
    
    def __str__(self):
        return f"{self.title[:100]}... ({self.year})"
    
    def get_authors_list(self):
        """Convert authors string to list."""
        if self.authors:
            return [author.strip() for author in self.authors.split(',')]
        return []
    
    def get_short_title(self, max_length=100):
        """Get truncated title for display."""
        if len(self.title) <= max_length:
            return self.title
        return self.title[:max_length] + '...'


class APIUsageLog(models.Model):
    """
    Model to track API usage and rate limiting.
    """
    api_name = models.CharField(max_length=50)
    endpoint = models.CharField(max_length=255)
    request_count = models.IntegerField(default=0)
    success_count = models.IntegerField(default=0)
    error_count = models.IntegerField(default=0)
    last_request = models.DateTimeField(auto_now=True)
    date = models.DateField(auto_now_add=True)
    
    class Meta:
        unique_together = ['api_name', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.api_name} - {self.date} ({self.request_count} requests)"
    
    @classmethod
    def log_request(cls, api_name, endpoint, success=True):
        """Log API request usage."""
        today = timezone.now().date()
        log, created = cls.objects.get_or_create(
            api_name=api_name,
            date=today,
            defaults={'endpoint': endpoint}
        )
        log.request_count += 1
        if success:
            log.success_count += 1
        else:
            log.error_count += 1
        log.save()
        return log