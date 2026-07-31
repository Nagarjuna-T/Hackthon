import os
import requests
from flask import current_app

def send_password_reset_sms(phone, reset_code):
    """Send password reset code via SMS (placeholder - integrate with SMS provider)"""
    print(f"[SMS] Password reset code {reset_code} sent to {phone}")
    return True

def send_booking_confirmation_sms(phone, booking_details):
    """Send booking confirmation SMS"""
    print(f"[SMS] Booking confirmed for {phone}: {booking_details}")
    return True

def get_google_provider_cfg():
    """Get Google OAuth configuration"""
    try:
        discovery_url = current_app.config['GOOGLE_DISCOVERY_URL']
        return requests.get(discovery_url).json()
    except:
        return None

def allowed_file(filename):
    """Check if uploaded file has allowed extension"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

