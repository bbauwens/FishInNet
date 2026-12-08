from django import forms
from django.contrib.auth.models import User
from .models import AnglerPost, Comment, Likes, AnglerProfile, ConservationInfo



class SignUpForm(forms.ModelForm):
    username = forms.CharField(max_length=20)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())
    class Meta:
        model = User
        fields = ['username', 'email']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError(
                "The Passwords in the two fields don't match. Please try again."
            )
        return cleaned_data

class AnglerPostForm(forms.ModelForm):
    class Meta:
        model = AnglerPost
        fields = ['title', 'fish_species', 'lake_name', 'baits_used', 'weather_conditions', 'location', 'description','image']
    def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['weather_conditions'].required = False  # Make weather_conditions optional
            self.fields['location'].required = False  # Make location optional

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']

class AnglerProfileForm(forms.ModelForm):
    class Meta:
        model = AnglerProfile
        fields = ['bio', 'profile_picture', 'location']

class ConservationInfoForm(forms.ModelForm):
    class Meta:
        model = ConservationInfo
        fields = ['title', 'description', 'date', 'location'] 

class LikesForm(forms.ModelForm):
    class Meta:
        model = Likes
        fields = []  # No fields to display, as it's just a like action

