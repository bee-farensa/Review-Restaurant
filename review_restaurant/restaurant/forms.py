from django import forms
from django.contrib.auth.hashers import make_password
from .models import Restaurant, Foodie, Review

class RestaurantForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = ['nama', 'lokasi', 'kategori', 'no_telp', 'deskripsi']

class FoodieForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = Foodie
        fields = ['username', 'email']
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Password tidak cocok!")
        return cleaned_data
    
    def save(self, commit=True):
        foodie = super().save(commit=False)
        foodie.password = make_password(self.cleaned_data['password'])
        if commit:
            foodie.save()
        return foodie

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'komentar']