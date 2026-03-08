"""
Firebase Cloud Messaging service
Push notification yuborish uchun
"""
import json
import os
import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request


SCOPES = ['https://www.googleapis.com/auth/firebase.messaging']


def get_access_token():
    """Firebase access token olish"""
    # Service account JSON ni env dan o'qish
    sa_json = os.environ.get('FIREBASE_SERVICE_ACCOUNT_JSON')
    if not sa_json:
        # Yoki fayl yo'lidan
        sa_file = os.environ.get('FIREBASE_SERVICE_ACCOUNT_FILE', 
                                  '/var/www/Xanna/firebase-service-account.json')
        with open(sa_file, 'r') as f:
            sa_info = json.load(f)
    else:
        sa_info = json.loads(sa_json)

    credentials = service_account.Credentials.from_service_account_info(
        sa_info, scopes=SCOPES
    )
    credentials.refresh(Request())
    return credentials.token


def send_push_notification(token: str, title: str, body: str) -> bool:
    """
    Bitta qurilmaga push notification yuborish
    """
    project_id = os.environ.get('FIREBASE_PROJECT_ID', 'xanna-app')

    try:
        access_token = get_access_token()
    except Exception as e:
        print(f"FCM token xatosi: {e}")
        return False

    url = f"https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"

    payload = {
        "message": {
            "token": token,
            "notification": {
                "title": title,
                "body":  body,
            },
            "webpush": {
                "notification": {
                    "title": title,
                    "body":  body,
                    "icon":  "/logo.png",
                    "badge": "/logo.png",
                }
            }
        }
    }

    try:
        res = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type":  "application/json",
            },
            json=payload,
            timeout=10
        )
        return res.status_code == 200
    except Exception as e:
        print(f"FCM yuborishda xato: {e}")
        return False


def send_birthday_notification(user) -> int:
    """
    Userning barcha qurilmalariga tug'ilgan kun bildirish
    Qaytaradi: muvaffaqiyatli yuborilgan bildirishnomalar soni
    """
    from .models import FCMToken
    tokens  = FCMToken.objects.filter(user=user).values_list('token', flat=True)
    name    = user.get_full_name() or 'Aziz foydalanuvchi'
    title   = "🎂 Tug'ilgan kun muborak!"
    body    = f"{name}, XANNA jamoasi sizni tabrikleydi! Baxtli bo'ling! 🌸"
    count   = 0

    for token in tokens:
        if send_push_notification(token, title, body):
            count += 1
        else:
            # Eski/noto'g'ri tokenni o'chirish
            FCMToken.objects.filter(token=token).delete()

    return count