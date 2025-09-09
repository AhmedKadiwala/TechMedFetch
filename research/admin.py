"""
Django admin configuration for research models.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import SearchQuery, ResearchPaper, APIUsageLog


@admin.register(SearchQuery)
class SearchQueryAdmin(admin.ModelAdmin):
    list_display = ['topic', 'research_field', 'date_from', 'date_to', 'created_at', 'results_count', 'is_expired_status']
    list_filter = ['research_field', 'created_at', 'is_active']
    search_fields = ['topic', 'query_hash']
    readonly_fields = ['query_hash', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    def results_count(self, obj):
        return obj.get_results_count()
    results_count.short_description = 'Results Count'
    
    def is_expired_status(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expired</span>')
        return format_html('<span style="color: green;">Active</span>')
    is_expired_status.short_description = 'Cache Status'


@admin.register(ResearchPaper)
class ResearchPaperAdmin(admin.ModelAdmin):
    list_display = ['get_short_title', 'authors_truncated', 'year', 'source', 'journal_truncated', 'created_at']
    list_filter = ['source', 'year', 'created_at']
    search_fields = ['title', 'authors', 'journal', 'doi']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def get_short_title(self, obj):
        return obj.get_short_title(80)
    get_short_title.short_description = 'Title'
    
    def authors_truncated(self, obj):
        if len(obj.authors) > 50:
            return obj.authors[:50] + '...'
        return obj.authors
    authors_truncated.short_description = 'Authors'
    
    def journal_truncated(self, obj):
        if obj.journal and len(obj.journal) > 30:
            return obj.journal[:30] + '...'
        return obj.journal or 'N/A'
    journal_truncated.short_description = 'Journal'


@admin.register(APIUsageLog)
class APIUsageLogAdmin(admin.ModelAdmin):
    list_display = ['api_name', 'date', 'request_count', 'success_count', 'error_count', 'success_rate']
    list_filter = ['api_name', 'date']
    readonly_fields = ['last_request']
    date_hierarchy = 'date'
    
    def success_rate(self, obj):
        if obj.request_count > 0:
            rate = (obj.success_count / obj.request_count) * 100
            color = 'green' if rate >= 90 else 'orange' if rate >= 70 else 'red'
            return format_html(f'<span style="color: {color};">{rate:.1f}%</span>')
        return 'N/A'
    success_rate.short_description = 'Success Rate'

