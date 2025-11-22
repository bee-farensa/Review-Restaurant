from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .models import Restaurant, Foodie, Review
from .forms import FoodieForm, ReviewForm
from rest_framework import viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import RestaurantSerializer, FoodieSerializer, ReviewSerializer, ReviewCreateSerializer


# Homepage - List Restoran
def home(request):
    restaurants = Restaurant.objects.all()
    return render(request, 'restaurant/home.html', {'restaurants': restaurants})

# Detail Restoran + Reviews
def restaurant_detail(request, id):
    restaurant = get_object_or_404(Restaurant, id=id)
    reviews = restaurant.reviews.all()
    return render(request, 'restaurant/detail.html', {
        'restaurant': restaurant,
        'reviews': reviews
    })

# Register Foodie
def register(request):
    if request.method == 'POST':
        form = FoodieForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registrasi berhasil! Silakan login.')
            return redirect('login')
        else:
            messages.error(request, 'Ada kesalahan dalam form!')
    else:
        form = FoodieForm()
    
    return render(request, 'restaurant/register.html', {'form': form})

# Login Foodie
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        try:
            foodie = Foodie.objects.get(username=username)
            if check_password(password, foodie.password):
                request.session['foodie_id'] = foodie.id
                request.session['username'] = foodie.username
                messages.success(request, f'Welcome back, {foodie.username}!')
                return redirect('home')
            else:
                messages.error(request, 'Password salah!')
        except Foodie.DoesNotExist:
            messages.error(request, 'Username tidak ditemukan!')
    
    return render(request, 'restaurant/login.html')

# Logout
def logout_view(request):
    request.session.flush()
    messages.success(request, 'Logout berhasil!')
    return redirect('home')

# Submit Review
def submit_review(request, restaurant_id):
    if 'foodie_id' not in request.session:
        messages.error(request, 'Silakan login dulu!')
        return redirect('login')
    
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.restaurant = restaurant
            review.foodie = Foodie.objects.get(id=request.session['foodie_id'])
            review.save()
            
            messages.success(request, 'Review berhasil ditambahkan!')
            return redirect('restaurant_detail', id=restaurant_id)
    else:
        form = ReviewForm()
    
    return render(request, 'restaurant/submit_review.html', {
        'form': form,
        'restaurant': restaurant
    })


# ========== API VIEWS (Django REST Framework) ==========



# API ViewSet untuk Restaurant
class RestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Restaurant.objects.all()
    serializer_class = RestaurantSerializer

# API ViewSet untuk Foodie
class FoodieViewSet(viewsets.ModelViewSet):
    queryset = Foodie.objects.all()
    serializer_class = FoodieSerializer

# API ViewSet untuk Review
class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ReviewCreateSerializer
        return ReviewSerializer

# API untuk Login
@api_view(['POST'])
def api_login(request):
    from django.contrib.auth.hashers import check_password
    
    username = request.data.get('username')
    password = request.data.get('password')
    
    try:
        foodie = Foodie.objects.get(username=username)
        if check_password(password, foodie.password):
            return Response({
                'message': 'Login berhasil',
                'foodie': FoodieSerializer(foodie).data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Password salah'
            }, status=status.HTTP_401_UNAUTHORIZED)
    except Foodie.DoesNotExist:
        return Response({
            'error': 'Username tidak ditemukan'
        }, status=status.HTTP_404_NOT_FOUND)