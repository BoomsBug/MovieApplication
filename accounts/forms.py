from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

GENRE_CHOICES = [
    ('', 'Not specified'),
    ('Action', 'Action'),
    ('Adventure', 'Adventure'),
    ('Animation', 'Animation'),
    ('Comedy', 'Comedy'),
    ('Crime', 'Crime'),
    ('Documentary', 'Documentary'),
    ('Drama', 'Drama'),
    ('Fantasy', 'Fantasy'),
    ('Horror', 'Horror'),
    ('Mystery', 'Mystery'),
    ('Romance', 'Romance'),
    ('Science Fiction', 'Science Fiction'),
    ('Thriller', 'Thriller'),
    ('Western', 'Western'),
]

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['display_name', 'bio', 'location', 'favourite_genre', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'A few words about your taste in film...'}),
            'display_name': forms.TextInput(attrs={'placeholder': 'How you want to appear to others'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, Country'}),
            'favourite_genre': forms.Select(choices=GENRE_CHOICES),
        }
        labels = {
            'display_name': 'Display Name',
            'bio': 'Bio',
            'location': 'Location',
            'favourite_genre': 'Favourite Genre',
            'avatar': 'Profile Photo',
        }