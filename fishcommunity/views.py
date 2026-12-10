from django.shortcuts import render,redirect, get_object_or_404
from .forms import ConservationInfoForm, SignUpForm, AnglerPostForm, CommentForm
from django.contrib.auth import login as auth_login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import AnglerPost, Comment, Likes, ConservationInfo, FailedLoginAttempt,AnglerProfile
from django.contrib.auth.models import User
from rest_framework import generics, request
from .serializers import AnglerPostSerializer, ConservationInfoSerializer
from rest_framework.permissions import AllowAny
import requests, boto3
from django.conf import settings
from django.core.cache import cache
import logging  
logger = logging.getLogger('MasterAnglerConservationInfoAudit')

# Create your views here.
def home(request):
    return render(request, 'fishcommunity/home.html')

def angler_posts(request):
    posts = AnglerPost.objects.all().order_by('-created_at')  # Fetch all posts ordered by creation date
    liked_posts = Likes.objects.filter(user=request.user).values_list('post_id', flat=True) if request.user.is_authenticated else []
    return render(request, 'fishcommunity/angler_posts.html', {'posts': posts, 'liked_posts': liked_posts})

def conservation_info(request):
    events = ConservationInfo.objects.all().order_by('-date')  # Fetch all conservation events ordered by date
    is_master_angler = request.user.groups.filter(name='Master Angler').exists() if request.user.is_authenticated else False
    return render(request, 'fishcommunity/conservation_info.html', {'events': events, 'is_master_angler': is_master_angler})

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

def login_view(request):
    if request.method == 'POST':
        ip_address = request.META.get('REMOTE_ADDR')
        cache_key = f'failed_login_attempts_{ip_address}'

        if cache.get(cache_key, 0) >= 5:
            return render(request, 'fishcommunity/login.html', {'form': AuthenticationForm(), 'error': 'Too many failed login attempts. Please try again later.'})
        
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            cache.delete(cache_key)

            FailedLoginAttempt.objects.filter(user=user).delete()

            auth_login(request, user)
            return redirect('home')  # Redirect to home page after successful login
        else:
            attempts = cache.get(cache_key, 0) + 1
            cache.set(cache_key, attempts, timeout=300)  # Lockout for 5 minutes after 5 failed attempts

            username = request.POST.get('username')

            try:
                user = User.objects.get(username=username)
                attempt, created = FailedLoginAttempt.objects.get_or_create(user=user)

                attempt.failed_attempts += 1
                attempt.save()

                if attempt.failed_attempts >= 3 and not attempt.notification_sent:
                    print(f"User {user.username} email notification sent.")
                    ses_client = boto3.client(
                        'ses',
                        region_name=settings.AWS_SES_REGION_NAME
                    )
                    ses_client.send_email(
                        Source=settings.AWS_SES_FROM_EMAIL,
                        Destination={'ToAddresses': [user.email]},
                        Message={
                            'Subject': {'Data': 'FishInNet - Multiple Failed Login Attempts'},
                            'Body': {'Text': {'Data': f'There have been 3 or more failed login attempts for your account. If this was not you, please contact a Master Angler for support.'}}
                        }
                    )
                    attempt.notification_sent = True
                    attempt.save()

            except User.DoesNotExist:
                pass
    else:
        form = AuthenticationForm()
    
    return render(request, 'fishcommunity/login.html', {'form': form})


def logout_view(request):
    auth_logout(request)
    return redirect('home')  # Redirect to home page after logout

def get_weather_data(lake_name):
  geo_url = "https://geocoding-api.open-meteo.com/v1/search"
  geo_response = requests.get(geo_url, params={"name": lake_name, "count": 1, "language": "en", "format": "json"})
  if geo_response.status_code == 200:
      geo_data = geo_response.json()
      if geo_data.get('results'):
          lat = geo_data['results'][0]['latitude']
          lon = geo_data['results'][0]['longitude']
          # Now use lat and lon to fetch weather data
          weather_url = "https://api.open-meteo.com/v1/forecast"
          weather_response = requests.get(weather_url, params={"latitude": lat, "longitude": lon, "current": "temperature_2m,wind_speed_10m", "temperature_unit": "fahrenheit", "windspeed_unit": "mph"})
          if weather_response.status_code == 200:
              return weather_response.json()
  return None

@login_required
def create_post(request):
    if request.method == 'POST':
        form = AnglerPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.angler = request.user
            weather_data = get_weather_data(post.lake_name)
            if weather_data:
                post.weather_conditions = f"Temperature: {weather_data['current']['temperature_2m']}°F, Wind Speed: {weather_data['current']['wind_speed_10m']} mph"
            post.weather_conditions = f"Temperature: {weather_data['current']['temperature_2m']}°F, Wind Speed: {weather_data['current']['wind_speed_10m']} mph" if weather_data else "Weather data not available"
            post.save()
            return redirect('angler_posts')
    else:
        form = AnglerPostForm()
    return render(request, 'fishcommunity/create_post.html', {'form': form})

@login_required
def edit_post(request, post_id):
    post = get_object_or_404(AnglerPost, id=post_id)
    if post.angler != request.user and not is_master_angler(request.user):
        return redirect('angler_posts')  # Redirect if the user is not the owner of the post
    
    if request.method == 'POST':
            form = AnglerPostForm(request.POST, instance=post)
            if form.is_valid():
                form.save()
                return redirect('angler_posts')
    else:
        form = AnglerPostForm(instance=post)
    return render(request, 'fishcommunity/edit_post.html', {'form': form, 'post': post})

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(AnglerPost, id=post_id)
    if post.angler != request.user and not is_master_angler(request.user):
        return redirect('angler_posts')  # Redirect if the user is not the owner of the

    if request.method == 'POST':
        if post.image:
            post.image.delete(save=False)
        post.delete()

        return redirect('angler_posts')
    return render(request, 'fishcommunity/delete_post.html', {'post': post})

@login_required
def comment_post(request, post_id):
    post = get_object_or_404(AnglerPost, id=post_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect('angler_posts')
    else:
        form = CommentForm()
    return render(request, 'fishcommunity/comment_post.html', {'form': form, 'post': post})

@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, author=request.user)
    
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('angler_posts')
    else:
        form = CommentForm(instance=comment)
    return render(request, 'fishcommunity/edit_comment.html', {'form': form, 'comment': comment})

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, author=request.user)

    if request.method == 'POST':
        comment.delete()
        return redirect('angler_posts')
    return render(request, 'fishcommunity/delete_comment.html', {'comment': comment})

@login_required
def like_post(request, post_id):
    post = get_object_or_404(AnglerPost, id=post_id)
    like, created = Likes.objects.get_or_create(post=post, user=request.user)
    if not created:
        # If the like already exists, remove it (unlike)
        like.delete()
    return redirect('angler_posts')

def is_master_angler(user):
    return user.groups.filter(name='Master Angler').exists()
@login_required
@user_passes_test(is_master_angler)
def manage_accounts(request):
    users = User.objects.all().order_by('username')  # Fetch all users ordered by username
    return render(request, 'fishcommunity/manage_accounts.html', {'users': users})


@login_required
@user_passes_test(is_master_angler)
def conservation_post(request):
    if request.method == 'POST':
        form = ConservationInfoForm(request.POST)
        if form.is_valid():
            conservation_info = form.save(commit=False)
            conservation_info.created_by = request.user
            conservation_info.save()
            conservation_info.save()
            logger.info(f'{request.user.username} | CREATE | {conservation_info.title} | ID: {conservation_info.id}')
            return redirect('conservation_info')
    else:
        form = ConservationInfoForm()
    return render(request, 'fishcommunity/conservation_post.html', {'form': form})

@login_required
@user_passes_test(is_master_angler)
def edit_conservation_post(request, event_id):
    conservation_info = get_object_or_404(ConservationInfo, id=event_id)
    if request.method == 'POST':
        form = ConservationInfoForm(request.POST, instance=conservation_info)
        if form.is_valid():
            form.save()
            logger.info(f'{request.user.username} | EDIT | {conservation_info.title} | ID: {conservation_info.id}')
            return redirect('conservation_info')
    else:
        form = ConservationInfoForm(instance=conservation_info)
    return render(request, 'fishcommunity/edit_conservation_post.html', {'form': form, 'conservation_info': conservation_info})

@login_required
@user_passes_test(is_master_angler)
def delete_conservation_post(request, event_id):
    conservation_info = get_object_or_404(ConservationInfo, id=event_id)
    if request.method == 'POST':
        event_title = conservation_info.title
        event_id = conservation_info.id
        conservation_info.delete()
        logger.info(f'{request.user.username} | DELETE | {event_title} | ID: {event_id}')
        return redirect('conservation_info')
    return render(request, 'fishcommunity/delete_conservation_post.html', {'event': conservation_info})

@login_required
@user_passes_test(is_master_angler)
def toggle_user_status(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST' and user != request.user:  # masterangler cannot deactivate themselves
        if user.is_active:
            user.is_active = False
        else:
            user.is_active = True
        user.save()
        return redirect('manage_accounts')

@login_required
@user_passes_test(is_master_angler)
def delete_account(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user == request.user:
        # Prevent the master angler from deleting their own account
        return redirect('manage_accounts')  
    if request.method == 'POST':
        user.delete()
        return redirect('manage_accounts')
    return render(request, 'fishcommunity/delete_account.html', {'account': user})

class AnglerPostListView(generics.ListAPIView):
    queryset = AnglerPost.objects.all().order_by('-created_at')
    serializer_class = AnglerPostSerializer
    permission_classes = [AllowAny]  # Allow any user (authenticated or not) to access this view

class ConservationInfoListView(generics.ListAPIView):
    queryset = ConservationInfo.objects.all().order_by('-created_at')
    serializer_class = ConservationInfoSerializer
    permission_classes = [AllowAny]  # Allow any user (authenticated or not) to access this view

@login_required
def report_post(request, post_id):
    post = get_object_or_404(AnglerPost, id=post_id)

    if request.method == 'POST':
       master_anglers = User.objects.filter(groups__name='Master Angler', is_active=True).exclude(email='')

       for master_angler in master_anglers:
           ses_client = boto3.client('ses', region_name=settings.AWS_SES_REGION_NAME)
           ses_client.send_email(
               Source=settings.AWS_SES_FROM_EMAIL,
               Destination={'ToAddresses': [master_angler.email]},
               Message={
                   'Subject': {'Data': 'Reported Post'},
                   'Body': {'Text': {'Data': f'The post titled "{post.title}" (Post ID: {post.id}) has been reported.'}}
               }
           )
    return redirect('angler_posts')

