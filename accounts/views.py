from django.shortcuts import render

# Create your views here.



from django.shortcuts import render, redirect
from django.contrib.auth import login, get_user_model
from django.contrib.auth.forms import UserCreationForm


User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'password1', 'password2')

def signup(request): # if the user submitted the form
    if request.method == 'POST':
        # Create a form object using the submitted data
        form = CustomUserCreationForm(request.POST)
        if form.is_valid(): # Check if form data is valid
            # Create and save new user
            user = form.save()

            # Log in the user
            login(request, user)

            # redirect to "Home" page
            return redirect('home')
    else: # Page is being loaded normally
        # Create empty sign up form
        form = CustomUserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})


from django.contrib.auth.decorators import login_required
from .forms import ProfileEditForm

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'accounts/edit_profile.html', {'form': form})