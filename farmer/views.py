from django.shortcuts import render, redirect


def login_view(request):
    return render(request, 'farmer/login.html')


def register_view(request):
    if request.method == 'POST':

        # For now, just take the registration details
        # We will connect email OTP in the next step.

        email = request.POST.get('email')

        # Temporarily store email in session
        request.session['registration_email'] = email

        # Go to OTP verification page
        return redirect('verify_otp')

    return render(request, 'farmer/register.html')


def verify_otp_view(request):
    return render(request, 'farmer/verify_otp.html')