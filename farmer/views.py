from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password
from django.contrib import messages

from .mongodb import users_collection


def login_view(request):
    return render(request, 'farmer/login.html')


def register_view(request):

    if request.method == 'POST':

        # Get form data
        full_name = request.POST.get('full_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')

        state = request.POST.get('state')
        district = request.POST.get('district')
        panchayat = request.POST.get('panchayat')

        farmer_type = request.POST.get('farmer_type')
        primary_crop = request.POST.get('primary_crop')

        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # -----------------------------
        # PASSWORD CHECK
        # -----------------------------

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'farmer/register.html')

        # -----------------------------
        # CHECK EXISTING USER
        # -----------------------------

        existing_user = users_collection.find_one({
            "$or": [
                {"username": username},
                {"email": email}
            ]
        })

        if existing_user:
            messages.error(
                request,
                "Username or email already exists."
            )
            return render(request, 'farmer/register.html')

        # -----------------------------
        # CREATE USER DOCUMENT
        # -----------------------------

        user_data = {

            "full_name": full_name,

            "username": username,

            "email": email,

            "phone": phone,

            "location": {
                "state": state,
                "district": district,
                "panchayat": panchayat
            },

            "farming": {
                "farmer_type": farmer_type,
                "primary_crop": primary_crop
            },

            # Never store plain password
            "password": make_password(password),

            # OTP verification will use this later
            "is_verified": False
        }

        # -----------------------------
        # INSERT INTO MONGODB
        # -----------------------------

        result = users_collection.insert_one(user_data)

        print("USER CREATED:", result.inserted_id)

        # Store email temporarily for OTP
        request.session['registration_email'] = email

        # Go to OTP page
        return redirect('verify_otp')

    return render(request, 'farmer/register.html')


def verify_otp_view(request):
    return render(request, 'farmer/verify_otp.html')


def user_dashboard(request):
    return render(request, 'farmer/userdashboard.html')