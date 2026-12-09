from django import forms
from django.contrib.auth.models import User
from .models import AnglerPost, Comment, Likes, AnglerProfile, ConservationInfo
from pillow_heif import register_heif_opener
register_heif_opener()
from django.core.files.uploadedfile import UploadedFile



class SignUpForm(forms.ModelForm):
    username = forms.CharField(max_length=20)
    email = forms.EmailField()
    password = forms.CharField(min_length=8, widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())
    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_password(self):
        password = self.cleaned_data.get('password')

        if not any(char.isupper() for char in password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")
        if not any(not char.isalnum() and not char.isspace() for char in password):
            raise forms.ValidationError("Password must contain at least one special character.")
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError(
                "The Passwords in the two fields don't match. Please try again."
            )
        return cleaned_data

class AnglerPostForm(forms.ModelForm):
    class Meta:
        model = AnglerPost
        fields = ['title', 'fish_species', 'lake_name', 'baits_used', 'weather_conditions', 'location', 'location_privacy', 'description','image']
    def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['weather_conditions'].required = False  # Make weather_conditions optional
            self.fields['location'].required = False  # Make location optional
            self.fields['location'].help_text = "Only enter a general area, such as Omaha, Nebraska, when selecting General Location."
            self.fields['location_privacy'].help_text = "Specific shares your lake and location. General only shares the general area. Private hides both!"

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if isinstance(image, UploadedFile):
            if image.size >= 8 * 1024 * 1024:  # 8MB limit
                raise forms.ValidationError("Image file size must be under 8MB.")

            allowed_types = ['JPEG', 'JPG', 'PNG', 'HEIF', 'HEIC', 'MPO']
            
            if image.image.format not in allowed_types:
                raise forms.ValidationError("Unsupported image type. Allowed types are: JPEG, JPG, PNG, HEIF, HEIC, MPO.")
        return image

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

