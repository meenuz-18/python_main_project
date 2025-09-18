from django import forms
from django.contrib.auth.models import User
from .models import Profile, ServiceCategory, Service , Booking

class RegisterForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
    user_type = forms.ChoiceField(choices=[("customer", "Customer"), ("worker", "Worker")])

    class Meta:
        model = User
        fields = ["username", "email"]

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match!")

        return cleaned_data
    
class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["phone", "address", "profile_picture"]
        widgets = {
            "phone": forms.TextInput(attrs={"class": "w-full border p-2 mb-2 rounded"}),
            "address": forms.Textarea(attrs={"class": "w-full border p-2 mb-2 rounded", "rows": 3}),
            "profile_picture": forms.ClearableFileInput(attrs={"class": "w-full border p-2 mb-2 rounded"}),
        }

class ServiceCategoryForm(forms.ModelForm):
    class Meta:
        model = ServiceCategory
        fields = ['name', 'description', 'image']

class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['category', 'name', 'description', 'base_price', 'image']

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['scheduled_date']
        widgets = {
            'scheduled_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

