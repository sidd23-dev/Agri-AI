import os
import random
import uuid
from datetime import datetime, timezone

from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages
from django.core.mail import send_mail
from django.core.files.storage import FileSystemStorage
from django.conf import settings

from .mongodb import users_collection


def login_view(request):
    """
    Login View: Validates user credentials against MongoDB, checks email verification status,
    and creates an authenticated user session.
    """
    if request.session.get('username'):
        return redirect('dashboard')

    if request.method == 'POST':
        username_input = request.POST.get('username', '').strip()
        password_input = request.POST.get('password', '').strip()

        if not username_input or not password_input:
            messages.error(request, "Please enter both username and password.")
            return render(request, 'farmer/login.html')

        # Find user by username or email
        user = users_collection.find_one({
            "$or": [
                {"username": username_input},
                {"email": username_input}
            ]
        })

        if not user or not check_password(password_input, user.get('password', '')):
            messages.error(request, "Invalid username or password.")
            return render(request, 'farmer/login.html')

        # Check if email is verified
        if not user.get('is_verified', False):
            user_email = user.get('email')
            request.session['registration_email'] = user_email
            messages.warning(
                request,
                "Your account is not verified yet. Please enter the OTP sent to your email."
            )

            # Re-send verification OTP
            otp_code = str(random.randint(100000, 999999))
            now = datetime.now(timezone.utc)
            users_collection.update_one(
                {"_id": user["_id"]},
                {"$set": {"otp": otp_code, "otp_created_at": now}}
            )

            try:
                send_mail(
                    subject="AgriAI - Verification Code",
                    message=f"Hello {user.get('full_name', 'Farmer')},\n\nYour email verification code for AgriAI is: {otp_code}\n\nThis code will expire in 5 minutes.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user_email],
                    fail_silently=False,
                )
            except Exception as e:
                print("Error sending OTP email during login:", e)

            return redirect('verify_otp')

        # Create session
        request.session['user_id'] = str(user['_id'])
        request.session['username'] = user['username']

        messages.success(request, f"Welcome back, {user.get('full_name', user['username'])}!")
        return redirect('dashboard')

    return render(request, 'farmer/login.html')


def register_view(request):
    """
    Registration View: Accepts form input including profile photo upload,
    creates a pending user account in MongoDB, sends OTP verification email.
    """
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone = request.POST.get('phone', '').strip()

        state = request.POST.get('state', '').strip()
        district = request.POST.get('district', '').strip()
        panchayat = request.POST.get('panchayat', '').strip()

        farmer_type = request.POST.get('farmer_type', '').strip()
        primary_crop = request.POST.get('primary_crop', '').strip()

        password = request.POST.get('password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()

        # Password validation
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'farmer/register.html')

        if len(password) < 6:
            messages.error(request, "Password must be at least 6 characters long.")
            return render(request, 'farmer/register.html')

        # Existing user check
        existing_user = users_collection.find_one({
            "$or": [
                {"username": username},
                {"email": email}
            ]
        })

        if existing_user:
            messages.error(request, "Username or email already exists. Please login or use different credentials.")
            return render(request, 'farmer/register.html')

        # Profile Photo Upload Handling
        profile_photo_url = None
        if request.FILES.get('profile_photo'):
            photo_file = request.FILES['profile_photo']
            ext = os.path.splitext(photo_file.name)[1].lower()
            if ext in ['.jpg', '.jpeg', '.png', '.webp']:
                upload_dir = os.path.join(settings.MEDIA_ROOT, 'profile_photos')
                os.makedirs(upload_dir, exist_ok=True)

                filename = f"user_{username}_{uuid.uuid4().hex[:8]}{ext}"
                fs = FileSystemStorage(location=upload_dir, base_url='/media/profile_photos/')
                saved_filename = fs.save(filename, photo_file)
                profile_photo_url = f"/media/profile_photos/{saved_filename}"

        # Generate 6-digit OTP
        otp_code = str(random.randint(100000, 999999))
        now = datetime.now(timezone.utc)

        # Create user document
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
            "password": make_password(password),
            "profile_photo": profile_photo_url,
            "is_verified": False,
            "otp": otp_code,
            "otp_created_at": now
        }

        # Insert document into MongoDB
        result = users_collection.insert_one(user_data)
        print("USER CREATED IN MONGODB:", result.inserted_id)

        # Send OTP email
        try:
            send_mail(
                subject="AgriAI - Verification Code",
                message=f"Hello {full_name},\n\nThank you for registering with AgriAI!\nYour 6-digit email verification code is: {otp_code}\n\nThis code is valid for 5 minutes.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            messages.success(request, f"Verification code sent to {email}.")
        except Exception as e:
            print("Error sending OTP email:", e)
            messages.warning(request, "Could not send OTP email automatically. You can click 'Resend OTP' on the verification page.")

        # Store email in session for verification
        request.session['registration_email'] = email
        return redirect('verify_otp')

    return render(request, 'farmer/register.html')


def verify_otp_view(request):
    """
    Verify OTP View: Checks submitted 6-digit OTP code against MongoDB record.
    Marks account as verified upon success.
    """
    email = request.session.get('registration_email')
    if not email:
        messages.error(request, "No pending registration session found. Please register first.")
        return redirect('register')

    if request.method == 'POST':
        submitted_otp = request.POST.get('otp', '').strip()
        user = users_collection.find_one({"email": email})

        if not user:
            messages.error(request, "User account not found. Please register again.")
            return redirect('register')

        stored_otp = user.get('otp')
        created_at = user.get('otp_created_at')

        is_expired = False
        if created_at:
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            elapsed_seconds = (datetime.now(timezone.utc) - created_at).total_seconds()
            if elapsed_seconds > 300:  # 5 minutes expiration
                is_expired = True

        if submitted_otp and submitted_otp == stored_otp and not is_expired:
            # Mark account as verified and clear OTP
            users_collection.update_one(
                {"email": email},
                {
                    "$set": {"is_verified": True},
                    "$unset": {"otp": "", "otp_created_at": ""}
                }
            )
            # Clear temporary session data
            request.session.pop('registration_email', None)

            messages.success(request, "Email verified successfully! You can now log in with your credentials.")
            return redirect('login')

        if is_expired:
            messages.error(request, "The OTP has expired. Please click 'Resend OTP' for a new code.")
        else:
            messages.error(request, "Invalid verification code. Please check your email and try again.")

    return render(request, 'farmer/verify_otp.html', {'email': email})


def resend_otp_view(request):
    """
    Resend OTP View: Generates a new OTP and re-sends verification email.
    """
    email = request.session.get('registration_email')
    if not email:
        messages.error(request, "Session expired. Please register again.")
        return redirect('register')

    user = users_collection.find_one({"email": email})
    if not user:
        messages.error(request, "Account not found.")
        return redirect('register')

    otp_code = str(random.randint(100000, 999999))
    now = datetime.now(timezone.utc)

    users_collection.update_one(
        {"email": email},
        {"$set": {"otp": otp_code, "otp_created_at": now}}
    )

    try:
        send_mail(
            subject="AgriAI - Verification Code",
            message=f"Hello {user.get('full_name', 'Farmer')},\n\nYour new AgriAI email verification code is: {otp_code}\n\nThis code will expire in 5 minutes.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        messages.success(request, f"A new verification code has been sent to {email}.")
    except Exception as e:
        print("Error resending OTP email:", e)
        messages.error(request, "Failed to send email. Please check your network or try again later.")

    return redirect('verify_otp')


def user_dashboard(request):
    """
    User Dashboard View: Requires active authenticated user session.
    Retrieves farmer details from MongoDB and renders the dashboard.
    """
    username = request.session.get('username')
    if not username:
        messages.warning(request, "Please log in to access your dashboard.")
        return redirect('login')

    user = users_collection.find_one({"username": username})
    if not user:
        request.session.flush()
        messages.error(request, "Session invalid. Please log in again.")
        return redirect('login')

    context = {
        'user': user
    }
    return render(request, 'farmer/userdashboard.html', context)


def logout_view(request):
    """
    Logout View: Flushes authenticated session and redirects to login.
    """
    request.session.flush()
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


def farmer_details(request):
    return render(request, 'farmer/farmer_details.html')

def ai_chat_view(request):
    if not request.session.get('username'):
        return redirect('login')

    return render(request, 'farmer/ai_chat.html')

def profile_view(request):
    username = request.session.get('username')

    if not username:
        messages.warning(request, "Please log in first.")
        return redirect('login')

    user = users_collection.find_one({"username": username})

    if not user:
        request.session.flush()
        return redirect('login')

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone = request.POST.get('phone', '').strip()
        state = request.POST.get('state', '').strip()
        district = request.POST.get('district', '').strip()
        panchayat = request.POST.get('panchayat', '').strip()
        farmer_type = request.POST.get('farmer_type', '').strip()
        primary_crop = request.POST.get('primary_crop', '').strip()

        existing_email = users_collection.find_one({
            "email": email,
            "_id": {"$ne": user["_id"]}
        })

        if existing_email:
            messages.error(request, "This email is already used by another account.")
            return redirect('profile')

        update_data = {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "location.state": state,
            "location.district": district,
            "location.panchayat": panchayat,
            "farming.farmer_type": farmer_type,
            "farming.primary_crop": primary_crop
        }

        if request.FILES.get('profile_photo'):
            photo = request.FILES['profile_photo']
            ext = os.path.splitext(photo.name)[1].lower()

            if ext not in ['.jpg', '.jpeg', '.png', '.webp']:
                messages.error(request, "Please upload a JPG, PNG or WEBP image.")
                return redirect('profile')

            upload_dir = os.path.join(settings.MEDIA_ROOT, 'profile_photos')
            os.makedirs(upload_dir, exist_ok=True)

            filename = f"user_{username}_{uuid.uuid4().hex[:8]}{ext}"
            fs = FileSystemStorage(
                location=upload_dir,
                base_url='/media/profile_photos/'
            )
            saved_filename = fs.save(filename, photo)
            update_data["profile_photo"] = f"/media/profile_photos/{saved_filename}"

        users_collection.update_one(
            {"_id": user["_id"]},
            {"$set": update_data}
        )

        messages.success(request, "Your profile has been updated successfully.")
        return redirect('profile')

    return render(request, 'farmer/profile.html', {'user': user})