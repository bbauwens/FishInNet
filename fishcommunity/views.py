from django.shortcuts import render,redirect
from .forms import SignUpForm

# Create your views here.
def home(request):
    return render(request, 'fishcommunity/home.html')

def angler_posts(request):
    return render(request, 'fishcommunity/angler_posts.html')

def conservation_info(request):
    return render(request, 'fishcommunity/conservation_info.html')

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            return redirect('login')  # Redirect to login page after successful signup
    else:
        form = SignUpForm()
    return render(request, 'fishcommunity/signup.html', {'form': form})

def login(request):
    return render(request, 'fishcommunity/login.html') 
