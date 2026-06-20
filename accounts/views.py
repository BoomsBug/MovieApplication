from django.shortcuts import render

# Create your views here.



from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm

def signup(request): # if the user submitted the form
    if request.method == 'POST':
        # Create a form object using the submitted data
        form = UserCreationForm(request.POST)
        if form.is_valid(): # Check if form data is valid
            # Create and save new user
            user = form.save()

            # Log in the user
            login(request, user)

            # redirect to "Home" page
            return redirect('home')
    else: # Page is being loaded normally
        # Create empty sign up form
        form = UserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})