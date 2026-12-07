from django import forms
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import UploadedFile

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
    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        # Only check brand-new uploads, not the file that's already saved
        if isinstance(avatar, UploadedFile) and avatar.size > 2 * 1024 * 1024:
            raise forms.ValidationError("Please choose an image under 2 MB.")
        return avatar

    def save(self, commit=True):
        # Remember the avatar file currently stored in the database
        old_name = None
        if self.instance.pk:
            old_name = (
                User.objects.filter(pk=self.instance.pk)
                .values_list('avatar', flat=True)
                .first()
            )

        user = super().save(commit=commit)

        # If it was replaced or cleared, delete the old file from disk
        new_name = user.avatar.name if user.avatar else ''
        if commit and old_name and old_name != new_name:
            user.avatar.storage.delete(old_name)
        return user