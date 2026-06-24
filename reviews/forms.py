from django import forms
from .models import Review


# auto builds a form straight from the model fields in review
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'review_text', 'watched_at']
        widgets = {
            'watched_at': forms.DateInput(attrs={'type': 'date'}),
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 10}),
        }