"""
Forms for handling user search input and validation.
"""
from django import forms
from django.utils import timezone
from datetime import date


class SearchForm(forms.Form):
    """
    Form for research paper search with validation.
    """
    FIELD_CHOICES = [
        ('all', 'All Fields'),
        ('technology', 'Technology'),
        ('medicine', 'Medicine'),
    ]
    
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter research topic (e.g., "machine learning in healthcare")',
            'required': True
        }),
        help_text='Search terms for research papers'
    )
    
    date_from = forms.DateField(
        initial=date(2000, 1, 1),
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        help_text='Start date for search range'
    )
    
    date_to = forms.DateField(
        initial=timezone.now().date(),
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        help_text='End date for search range'
    )
    
    max_results = forms.IntegerField(
        min_value=1,
        max_value=200,
        initial=50,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 1,
            'max': 200
        }),
        help_text='Maximum number of results (1-200)'
    )
    
    research_field = forms.ChoiceField(
        choices=FIELD_CHOICES,
        initial='all',
        widget=forms.Select(attrs={
            'class': 'form-select'
        }),
        help_text='Filter by research field'
    )
    
    def clean(self):
        """Validate form data."""
        cleaned_data = super().clean()
        date_from = cleaned_data.get('date_from')
        date_to = cleaned_data.get('date_to')
        
        if date_from and date_to:
            if date_from > date_to:
                raise forms.ValidationError("Start date must be before end date.")
            
            if date_to > timezone.now().date():
                raise forms.ValidationError("End date cannot be in the future.")
            
            if date_from < date(2000, 1, 1):
                raise forms.ValidationError("Start date cannot be before January 1, 2000.")
        
        return cleaned_data