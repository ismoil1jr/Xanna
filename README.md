# 🚀 XANNA API Documentation

**Base URL:** `https://xannaofficial.uz`  
**Version:** 1.0  
**Last Updated:** February 11, 2026

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Authentication](#authentication)
3. [API Endpoints](#api-endpoints)
   - [Auth & User Management](#auth--user-management)
   - [Home & Landing](#home--landing)
   - [Tariffs & Subscription](#tariffs--subscription)
   - [AI Chat](#ai-chat)
   - [User Story](#user-story)
   - [Payment](#payment)
4. [Error Handling](#error-handling)
5. [Code Examples](#code-examples)

---

## Overview

### General Information

- **Protocol:** HTTPS only
- **Authentication:** JWT (JSON Web Tokens)
- **Content-Type:** `application/json` or `multipart/form-data`
- **Response Format:** JSON
- **Character Encoding:** UTF-8

### Important Notes

- ✅ All URLs **MUST** end with `/` (forward slash)
- ✅ All API endpoints start with `/api/` except `/register/` and `/login/`
- ✅ Use `Authorization: Bearer <token>` header for protected routes
- ✅ Timestamps are in UTC format
- ✅ File uploads use `multipart/form-data`

---

## Authentication

### JWT Token Structure

```javascript
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",  // Expires in 1 hour
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."  // Expires in 7 days
}
```

### Token Usage

```javascript
// Include in all protected requests
headers: {
  'Authorization': `Bearer ${accessToken}`,
  'Content-Type': 'application/json'
}
```

### Token Refresh Flow

```
1. Access token expires (401 error)
2. Call /api/token/refresh/ with refresh token
3. Get new access token
4. Retry original request
```

---

## API Endpoints

---

## Auth & User Management

### 1. Register

**Create new user account**

```http
POST /register/
```

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "first_name": "Ismoil",
  "last_name": "Erkinov",
  "phone_number": "+998901234567",
  "password1": "securepass123",
  "password2": "securepass123",
  "email": "ismoil@example.com"
}
```

**Field Requirements:**
- `first_name` (required, string): User first name
- `last_name` (optional, string): User last name
- `phone_number` (required, string): Format `+998XXXXXXXXX` (max 20 chars)
- `password1` (required, string): Min 8 characters
- `password2` (required, string): Must match password1
- `email` (optional, string): Valid email address

**Success Response (201):**
```json
{
  "success": true,
  "message": "Ro'yxatdan o'tish muvaffaqiyatli!",
  "user": {
    "id": 1,
    "phone_number": "+998901234567",
    "full_name": "Ismoil Erkinov"
  }
}
```

**Error Response (400):**
```json
{
  "success": false,
  "phone_number": ["Bu telefon raqami allaqachon ro'yxatdan o'tgan"],
  "password1": ["Parol juda oddiy"]
}
```

---

### 2. Login

**Authenticate user and get JWT tokens**

```http
POST /login/
```

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "phone_number": "+998901234567",
  "password": "securepass123"
}
```

**Success Response (200):**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Error Response (401):**
```json
{
  "detail": "No active account found with the given credentials"
}
```

**Usage Example:**
```javascript
const response = await fetch('https://xannaofficial.uz/login/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    phone_number: '+998901234567',
    password: 'securepass123'
  })
});

const data = await response.json();
localStorage.setItem('access_token', data.access);
localStorage.setItem('refresh_token', data.refresh);
```

---

### 3. Token Refresh

**Get new access token using refresh token**

```http
POST /api/token/refresh/
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Success Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

### 4. Logout

**Blacklist refresh token (logout user)**

```http
POST /api/logout/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Tizimdan muvaffaqiyatli chiqdingiz"
}
```

---

### 5. Get Profile

**Get current user profile**

```http
GET /api/me/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "phone_number": "+998901234567",
    "first_name": "Ismoil",
    "last_name": "Erkinov",
    "email": "ismoil@example.com",
    "profile_image": "https://xannaofficial.uz/media/profiles/user_1.jpg",
    "birth_date": "2000-01-15",
    "gender": "male",
    "language": "uz",
    "age": 24,
    "created_at": "2026-01-01T10:00:00Z"
  }
}
```

---

### 6. Update Profile

**Update user profile information**

```http
PATCH /api/me/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request Body (Form Data):**
```
first_name: Yangi Ism
last_name: Yangi Familiya
email: newemail@example.com
birth_date: 2000-01-15
gender: male
language: uz
profile_image: <file>
```

**Field Options:**
- `gender`: `male` or `female`
- `language`: `uz`, `ru`, or `en`
- `birth_date`: Format `YYYY-MM-DD`
- `profile_image`: JPG, PNG, WEBP (max 5MB)

**Success Response (200):**
```json
{
  "success": true,
  "message": "Profil yangilandi",
  "user": { ... }
}
```

---

### 7. Upload Profile Image

**Upload or update profile image**

```http
POST /api/me/image/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request Body (Form Data):**
```
image: <file>
```

**Image Requirements:**
- Max size: 5MB
- Formats: JPG, PNG, WEBP
- Recommended: Square aspect ratio (1:1)

**Success Response (200):**
```json
{
  "success": true,
  "message": "Rasm yuklandi",
  "profile_image": "https://xannaofficial.uz/media/profiles/user_1_new.jpg"
}
```

---

### 8. Delete Profile Image

**Remove profile image**

```http
DELETE /api/me/image/delete/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Rasm o'chirildi"
}
```

---

### 9. Change Password

**Change user password**

```http
POST /api/me/change-password/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "old_password": "oldpass123",
  "new_password1": "newpass456",
  "new_password2": "newpass456"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Parol muvaffaqiyatli o'zgartirildi. Qaytadan login qiling."
}
```

**Note:** User must login again after password change

---

### 10. Deactivate Account

**Temporarily deactivate account (can be restored by admin)**

```http
POST /api/me/deactivate/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Akkaunt deaktivatsiya qilindi. Qayta tiklash uchun admin bilan bog'laning."
}
```

---

### 11. Delete Account

**Permanently delete account (cannot be undone)**

```http
DELETE /api/me/delete/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "password": "userpassword123"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Akkaunt butunlay o'chirildi",
  "deleted_user_id": 1
}
```

⚠️ **Warning:** This action is permanent and cannot be reversed!

---

## Home & Landing

### 12. Get Home Page

**Get landing page, tariffs, or home data based on auth status**

```http
GET /api/
```

**Headers:**
```
Authorization: Bearer <access_token>  // Optional
```

**Response depends on user status:**

#### Case 1: Not Authenticated

**Response (200):**
```json
{
  "success": true,
  "is_authenticated": false,
  "has_subscription": false,
  "page_type": "landing"
}
```

**Frontend Action:** Show landing page with XANNA introduction

---

#### Case 2: Authenticated but No Subscription

**Response (200):**
```json
{
  "success": true,
  "is_authenticated": true,
  "has_subscription": false,
  "page_type": "subscription_required",
  "user": {
    "name": "Ismoil",
    "phone": "+998901234567"
  },
  "message": {
    "title": "🔒 Obuna sotib oling",
    "text": "XANNA bilan gaplashish uchun obuna kerak"
  },
  "tariffs": [
    {
      "id": 1,
      "name": "PREMIUM",
      "name_uz": "Premium",
      "price": 47000,
      "price_formatted": "47 000 so'm",
      "duration_days": 90,
      "duration_text": "90 kun",
      "features": [
        "✅ Barcha kategoriyalarga kirish",
        "✅ Cheksiz chat",
        "✅ Rasm yuklash va tahlil",
        "✅ Kunlik motivatsiya",
        "✅ Story yuklash"
      ],
      "purchase_url": "/api/tariffs/1/purchase/"
    }
  ]
}
```

**Frontend Action:** Show tariff selection page

---

#### Case 3: Authenticated with Active Subscription

**Response (200):**
```json
{
  "success": true,
  "is_authenticated": true,
  "has_subscription": true,
  "page_type": "home",
  "user": {
    "name": "Ismoil",
    "full_name": "Ismoil Erkinov",
    "phone": "+998901234567",
    "profile_image": "https://xannaofficial.uz/media/profiles/user_1.jpg"
  },
  "subscription": {
    "tariff_name": "PREMIUM",
    "expires_at": "12.05.2026",
    "days_remaining": 89
  },
  "motivation": {
    "text": "Ismoil, bugun sen ajoyib narsalarga qodirsan! 💪",
    "expires_in_hours": 4.5
  },
  "categories": [
    {
      "id": 1,
      "name": "Moda va uslub",
      "image": "https://xannaofficial.uz/media/categories/fashion.jpg",
      "chat_url": "/api/ai/quick-chat/1/"
    },
    {
      "id": 2,
      "name": "Salomatlik",
      "image": "https://xannaofficial.uz/media/categories/health.jpg",
      "chat_url": "/api/ai/quick-chat/2/"
    }
  ]
}
```

**Frontend Action:** Show home page with categories, motivation, and story

---

## Tariffs & Subscription

### 13. List Tariffs

**Get all available tariff plans**

```http
GET /api/tariffs/list/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "phone": "+998901234567",
    "name": "Ismoil Erkinov",
    "has_subscription": false
  },
  "tariffs": [
    {
      "id": 1,
      "name": "PREMIUM",
      "name_uz": "Premium",
      "price": 47000,
      "price_formatted": "47 000 so'm",
      "duration_days": 90,
      "duration_text": "3 oy"
    },
    {
      "id": 2,
      "name": "STANDARD",
      "name_uz": "Standart",
      "price": 25000,
      "price_formatted": "25 000 so'm",
      "duration_days": 30,
      "duration_text": "1 oy"
    }
  ]
}
```

---

### 14. Tariff Purchase Page

**Get payment provider selection for tariff**

```http
GET /api/tariffs/{tariff_id}/purchase/
```

**Example:**
```http
GET /api/tariffs/1/purchase/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "success": true,
  "tariff": {
    "id": 1,
    "name": "PREMIUM",
    "price": 47000,
    "price_formatted": "47 000 so'm",
    "duration_days": 90,
    "duration_text": "90 kun"
  },
  "payment_providers": [
    {
      "name": "Click",
      "logo": "https://click.uz/click/images/logo.svg",
      "payment_url": "/api/click/pay/1/",
      "description": "Click orqali to'lash"
    },
    {
      "name": "Payme",
      "logo": "https://payme.uz/logo.png",
      "payment_url": "/api/payme/pay/1/",
      "description": "Payme orqali to'lash"
    }
  ]
}
```

**Frontend Action:** 
1. Display tariff details
2. Show payment provider options (Click, Payme)
3. When user selects provider, redirect to `payment_url`

---

### 15. My Subscription

**Get current user's subscription status**

```http
GET /api/tariffs/my-subscription/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200) - Has Subscription:**
```json
{
  "success": true,
  "has_subscription": true,
  "subscription": {
    "id": 1,
    "tariff": {
      "id": 1,
      "name": "PREMIUM",
      "price": 47000,
      "duration_days": 90
    },
    "status": "active",
    "created_at": "12.02.2026",
    "expires_at": "12.05.2026",
    "days_remaining": 89,
    "is_expired": false
  }
}
```

**Success Response (200) - No Subscription:**
```json
{
  "success": true,
  "has_subscription": false,
  "message": "Sizda aktiv obuna yo'q",
  "subscription": null
}
```

---

## AI Chat

### 16. List Categories

**Get all AI chat categories**

```http
GET /api/ai/categories/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Requirements:**
- ✅ User must be authenticated
- ✅ User must have active subscription

**Success Response (200):**
```json
{
  "success": true,
  "categories": [
    {
      "id": 1,
      "name": "fashion",
      "name_uz": "Moda va uslub",
      "description": "Fashion va personal style bo'yicha maslahatlar",
      "image": "https://xannaofficial.uz/media/categories/fashion.jpg",
      "order": 1,
      "is_active": true
    },
    {
      "id": 2,
      "name": "health",
      "name_uz": "Salomatlik",
      "description": "Salomatlik va fitness maslahatlari",
      "image": "https://xannaofficial.uz/media/categories/health.jpg",
      "order": 2,
      "is_active": true
    }
  ]
}
```

**Error Response (403):**
```json
{
  "success": false,
  "error": "Obuna kerak. Avval obuna sotib oling."
}
```

---

### 17. Quick Chat - Send Message

**Send message to AI in specific category**

```http
POST /api/ai/quick-chat/{category_id}/
```

**Example:**
```http
POST /api/ai/quick-chat/1/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request Body (Form Data):**
```
session_id: 123           // Optional (frontend tracks this)
message: Sizning fikringiz?
images: <file>            // Optional, can send multiple
```

**Field Details:**
- `session_id` (optional, integer): Conversation session ID from previous response
- `message` (optional, string): Text message (required if no images)
- `images` (optional, files): Image files, max 5MB each, JPG/PNG/WEBP

**Success Response (201):**
```json
{
  "success": true,
  "session_id": 123,
  "category": {
    "id": 1,
    "name": "Moda va uslub"
  },
  "user_message": {
    "id": 456,
    "content": "Sizning fikringiz?",
    "created_at": "14:30"
  },
  "assistant_message": {
    "id": 457,
    "content": "Sizning savol juda qiziq! Men sizga quyidagilarni maslahat beraman...",
    "created_at": "14:30"
  }
}
```

**Important Notes:**
- First message creates new session and returns `session_id`
- Include `session_id` in subsequent messages to continue conversation
- Session is tracked by frontend (not server-side)
- New session = new conversation (history not saved between sessions)

**Example Flow:**
```javascript
// First message - no session_id
const firstMessage = await sendMessage(1, null, "Salom");
// Response: { session_id: 123, ... }

// Second message - include session_id
const secondMessage = await sendMessage(1, 123, "Davom eting");
// Response: { session_id: 123, ... }
```

---

### 18. Quick Chat - End Chat

**End current chat session**

```http
DELETE /api/ai/quick-chat/{category_id}/
```

**Example:**
```http
DELETE /api/ai/quick-chat/1/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "session_id": 123
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Chat tugatildi"
}
```

---

### 19. Refresh Motivation

**Get new daily motivation message**

```http
POST /api/ai/refresh-motivation/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "success": true,
  "motivation": {
    "text": "Ismoil, bugun sen ajoyib narsalarga qodirsan! Senga ishonaman! 💪",
    "created_at": "11.02.2026 14:30",
    "expires_at": "11.02.2026 19:30",
    "expires_in_hours": 5.0
  }
}
```

**Note:** Motivation auto-generates every 5 hours, but user can manually refresh

---

## User Story

### 20. Get Active Story

**Get today's active story (if exists)**

```http
GET /api/ai/story/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Requirements:**
- ✅ User must have active subscription
- ✅ Story lasts 24 hours

**Success Response (200) - Has Active Story:**
```json
{
  "success": true,
  "has_story": true,
  "story": {
    "id": 1,
    "image": "https://xannaofficial.uz/media/user_stories/2026/02/11/photo_abc123.jpg",
    "ai_response": "💖 Ismoil, bugun sen juda nafis ko'rinyapsan.\n🌿 Ranglar senga yarashibdi, biroz ochroq kiyim seni yanada ishonchli ko'rsatadi.\n💊 Bugun D vitamini ichishni unutmang.\n🚶 Kechqurun 15 daqiqa sayr qilib, hordiq chiqaring.",
    "is_active": true,
    "created_at": "2026-02-11T14:30:00Z",
    "expires_at": "2026-02-12T14:30:00Z",
    "time_remaining_hours": 23.5,
    "is_expired": false
  }
}
```

**Success Response (200) - No Active Story:**
```json
{
  "success": true,
  "has_story": false,
  "story": null,
  "message": "Bugun hali rasm yuklamagansiz"
}
```

---

### 21. Upload Story

**Upload daily story image (limit: 1 per day)**

```http
POST /api/ai/story/
```

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request Body (Form Data):**
```
image: <file>
```

**Image Requirements:**
- Max size: 10MB
- Formats: JPG, PNG, WEBP
- Limit: 1 upload per day

**Success Response (201):**
```json
{
  "success": true,
  "message": "Rasm yuklandi va AI tavsiya berdi!",
  "story": {
    "id": 1,
    "image": "https://xannaofficial.uz/media/user_stories/2026/02/11/photo_abc123.jpg",
    "ai_response": "💖 Ismoil, bugun sen ajoyib ko'rinyapsan!\n🌿 Ranglar senga mos kelmoqda...\n💊 Vitamin D ichishni unutmang.\n🚶 30 daqiqa yuring va hordiq chiqaring.",
    "is_active": true,
    "created_at": "2026-02-11T14:30:00Z",
    "expires_at": "2026-02-12T14:30:00Z",
    "time_remaining_hours": 24.0,
    "is_expired": false
  }
}
```

**Error Response (400) - Already Uploaded Today:**
```json
{
  "success": false,
  "error": "Bugun allaqachon rasm yuklagansiz. Ertaga qayta yuklang."
}
```

**AI Response Format:**
```
💖 [Ko'rinish haqida fikr]
🌿 [Salomatlik maslahati]
💊 [Vitamin/ozuqa tavsiyasi]
🚶 [Kunlik faoliyat tavsiyasi]
```

---

### 22. Story History

**Get all previous stories**

```http
GET /api/ai/story/history/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200):**
```json
{
  "success": true,
  "total": 7,
  "stories": [
    {
      "id": 7,
      "image": "https://xannaofficial.uz/media/user_stories/2026/02/11/photo1.jpg",
      "ai_response": "💖 Ismoil, bugun...",
      "created_at": "2026-02-11T14:30:00Z",
      "days_ago": 0
    },
    {
      "id": 6,
      "image": "https://xannaofficial.uz/media/user_stories/2026/02/10/photo2.jpg",
      "ai_response": "💖 Ismoil, kecha...",
      "created_at": "2026-02-10T12:00:00Z",
      "days_ago": 1
    },
    {
      "id": 5,
      "image": "https://xannaofficial.uz/media/user_stories/2026/02/09/photo3.jpg",
      "ai_response": "💖 Ismoil, 2 kun oldin...",
      "created_at": "2026-02-09T15:00:00Z",
      "days_ago": 2
    }
  ]
}
```

**Note:** History shows all stories (active + expired), ordered by newest first

---

## Payment

### 23. Click Payment

**Redirect to Click payment page**

```http
GET /api/click/pay/{tariff_id}/
```

**Example:**
```http
GET /api/click/pay/1/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:**
- Redirects to Click payment app/page
- Creates payment transaction in database
- User completes payment in Click
- Click calls webhook to update subscription

**Frontend Action:**
```javascript
// Simply redirect user to this URL
window.location.href = `https://xannaofficial.uz/api/click/pay/1/`;
```

---

### 24. Payme Payment

**Redirect to Payme payment page**

```http
GET /api/payme/pay/{tariff_id}/
```

**Example:**
```http
GET /api/payme/pay/1/
```

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:**
- Redirects to Payme payment app/page
- Creates payment transaction in database
- User completes payment in Payme
- Payme calls webhook to update subscription

**Frontend Action:**
```javascript
// Simply redirect user to this URL
window.location.href = `https://xannaofficial.uz/api/payme/pay/1/`;
```

---

### 25. Click Webhook

**Payment callback from Click (Backend only)**

```http
POST /api/click/webhook/
```

**Note:** This endpoint is called by Click payment system, not by frontend

---

### 26. Payme Webhook

**Payment callback from Payme (Backend only)**

```http
POST /api/payme/webhook/
```

**Note:** This endpoint is called by Payme payment system, not by frontend

---

## Error Handling

### Standard Error Response

```json
{
  "success": false,
  "error": "Error message here"
}
```

### HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 201 | Created | Resource created successfully |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Not authenticated or invalid token |
| 403 | Forbidden | No permission (e.g., no subscription) |
| 404 | Not Found | Resource not found |
| 500 | Internal Server Error | Server error |

### Common Error Responses

#### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

**Solution:** Include `Authorization: Bearer <token>` header

---

#### 403 Forbidden (No Subscription)
```json
{
  "success": false,
  "error": "Obuna kerak. Avval obuna sotib oling."
}
```

**Solution:** User must purchase subscription first

---

#### 400 Bad Request
```json
{
  "success": false,
  "phone_number": ["Bu telefon raqami allaqachon ro'yxatdan o'tgan"],
  "password": ["Parol juda qisqa"]
}
```

**Solution:** Fix validation errors in request

---

#### 404 Not Found
```json
{
  "detail": "Not found."
}
```

**Solution:** Check URL and resource ID

---

## Code Examples

### JavaScript/React Example

```javascript
// ============================================
// API Client Setup
// ============================================

const API_BASE = 'https://xannaofficial.uz';

class APIClient {
  constructor() {
    this.baseURL = API_BASE;
    this.accessToken = localStorage.getItem('access_token');
    this.refreshToken = localStorage.getItem('refresh_token');
  }

  // Set tokens
  setTokens(access, refresh) {
    this.accessToken = access;
    this.refreshToken = refresh;
    localStorage.setItem('access_token', access);
    localStorage.setItem('refresh_token', refresh);
  }

  // Clear tokens
  clearTokens() {
    this.accessToken = null;
    this.refreshToken = null;
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  // Get headers
  getHeaders(includeAuth = true) {
    const headers = {
      'Content-Type': 'application/json'
    };

    if (includeAuth && this.accessToken) {
      headers['Authorization'] = `Bearer ${this.accessToken}`;
    }

    return headers;
  }

  // Handle token refresh
  async refreshAccessToken() {
    if (!this.refreshToken) {
      throw new Error('No refresh token');
    }

    const response = await fetch(`${this.baseURL}/api/token/refresh/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh: this.refreshToken })
    });

    if (!response.ok) {
      this.clearTokens();
      throw new Error('Token refresh failed');
    }

    const data = await response.json();
    this.accessToken = data.access;
    localStorage.setItem('access_token', data.access);
    
    return data.access;
  }

  // Make request with auto token refresh
  async request(endpoint, options = {}) {
    let response = await fetch(`${this.baseURL}${endpoint}`, {
      ...options,
      headers: {
        ...this.getHeaders(options.includeAuth !== false),
        ...options.headers
      }
    });

    // If 401, try refreshing token
    if (response.status === 401 && this.refreshToken) {
      try {
        await this.refreshAccessToken();
        
        // Retry request with new token
        response = await fetch(`${this.baseURL}${endpoint}`, {
          ...options,
          headers: {
            ...this.getHeaders(options.includeAuth !== false),
            ...options.headers
          }
        });
      } catch (error) {
        this.clearTokens();
        window.location.href = '/login';
        throw error;
      }
    }

    return response;
  }

  // ============================================
  // AUTH METHODS
  // ============================================

  async register(data) {
    const response = await this.request('/register/', {
      method: 'POST',
      body: JSON.stringify(data),
      includeAuth: false
    });

    return response.json();
  }

  async login(phone_number, password) {
    const response = await this.request('/login/', {
      method: 'POST',
      body: JSON.stringify({ phone_number, password }),
      includeAuth: false
    });

    const data = await response.json();
    
    if (response.ok) {
      this.setTokens(data.access, data.refresh);
    }

    return data;
  }

  async logout() {
    const response = await this.request('/api/logout/', {
      method: 'POST',
      body: JSON.stringify({ refresh: this.refreshToken })
    });

    this.clearTokens();
    return response.json();
  }

  // ============================================
  // USER METHODS
  // ============================================

  async getProfile() {
    const response = await this.request('/api/me/');
    return response.json();
  }

  async updateProfile(data) {
    const formData = new FormData();
    for (let key in data) {
      formData.append(key, data[key]);
    }

    const response = await this.request('/api/me/', {
      method: 'PATCH',
      headers: { 'Authorization': `Bearer ${this.accessToken}` },
      body: formData
    });

    return response.json();
  }

  // ============================================
  // HOME
  // ============================================

  async getHome() {
    const response = await this.request('/api/', {
      includeAuth: !!this.accessToken
    });

    return response.json();
  }

  // ============================================
  // TARIFFS
  // ============================================

  async getTariffs() {
    const response = await this.request('/api/tariffs/list/');
    return response.json();
  }

  async getTariffPurchase(tariffId) {
    const response = await this.request(`/api/tariffs/${tariffId}/purchase/`);
    return response.json();
  }

  async getMySubscription() {
    const response = await this.request('/api/tariffs/my-subscription/');
    return response.json();
  }

  // ============================================
  // AI CHAT
  // ============================================

  async getCategories() {
    const response = await this.request('/api/ai/categories/');
    return response.json();
  }

  async sendMessage(categoryId, sessionId, message, images = null) {
    const formData = new FormData();
    
    if (sessionId) {
      formData.append('session_id', sessionId);
    }
    
    if (message) {
      formData.append('message', message);
    }
    
    if (images) {
      images.forEach(img => {
        formData.append('images', img);
      });
    }

    const response = await this.request(`/api/ai/quick-chat/${categoryId}/`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${this.accessToken}` },
      body: formData
    });

    return response.json();
  }

  async endChat(categoryId, sessionId) {
    const response = await this.request(`/api/ai/quick-chat/${categoryId}/`, {
      method: 'DELETE',
      body: JSON.stringify({ session_id: sessionId })
    });

    return response.json();
  }

  async refreshMotivation() {
    const response = await this.request('/api/ai/refresh-motivation/', {
      method: 'POST'
    });

    return response.json();
  }

  // ============================================
  // USER STORY
  // ============================================

  async getActiveStory() {
    const response = await this.request('/api/ai/story/');
    return response.json();
  }

  async uploadStory(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);

    const response = await this.request('/api/ai/story/', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${this.accessToken}` },
      body: formData
    });

    return response.json();
  }

  async getStoryHistory() {
    const response = await this.request('/api/ai/story/history/');
    return response.json();
  }

  // ============================================
  // PAYMENT
  // ============================================

  redirectToPayment(provider, tariffId) {
    // Redirect to payment page
    window.location.href = `${this.baseURL}/api/${provider}/pay/${tariffId}/`;
  }
}

// Export singleton
const api = new APIClient();
export default api;
```

---

### Usage Examples

```javascript
// ============================================
// REGISTER
// ============================================
const handleRegister = async () => {
  try {
    const result = await api.register({
      first_name: 'Ismoil',
      last_name: 'Erkinov',
      phone_number: '+998901234567',
      password1: 'securepass123',
      password2: 'securepass123',
      email: 'ismoil@example.com'
    });

    if (result.success) {
      alert('Ro\'yxatdan o\'tish muvaffaqiyatli!');
      // Redirect to login
    }
  } catch (error) {
    console.error('Register error:', error);
  }
};

// ============================================
// LOGIN
// ============================================
const handleLogin = async () => {
  try {
    const result = await api.login('+998901234567', 'securepass123');

    if (result.access) {
      // Login successful, redirect to home
      window.location.href = '/';
    }
  } catch (error) {
    console.error('Login error:', error);
  }
};

// ============================================
// GET HOME
// ============================================
const loadHome = async () => {
  try {
    const data = await api.getHome();

    if (!data.is_authenticated) {
      // Show landing page
      showLandingPage();
    } else if (!data.has_subscription) {
      // Show tariff selection
      showTariffs(data.tariffs);
    } else {
      // Show home page
      showHomePage(data);
    }
  } catch (error) {
    console.error('Home error:', error);
  }
};

// ============================================
// SEND MESSAGE
// ============================================
const handleSendMessage = async (categoryId, sessionId, message, images) => {
  try {
    const result = await api.sendMessage(categoryId, sessionId, message, images);

    if (result.success) {
      // Store session_id for next message
      setSessionId(result.session_id);
      
      // Display messages
      addMessage(result.user_message);
      addMessage(result.assistant_message);
    }
  } catch (error) {
    console.error('Send message error:', error);
  }
};

// ============================================
// UPLOAD STORY
// ============================================
const handleStoryUpload = async (file) => {
  try {
    const result = await api.uploadStory(file);

    if (result.success) {
      // Show story with AI response
      displayStory(result.story);
    }
  } catch (error) {
    console.error('Story upload error:', error);
  }
};

// ============================================
// PURCHASE TARIFF
// ============================================
const handlePurchase = async (tariffId, provider) => {
  // Redirect to payment
  api.redirectToPayment(provider, tariffId);
};
```

---

## Important Notes

### URL Rules

✅ **CORRECT:**
```
https://xannaofficial.uz/api/ai/categories/
https://xannaofficial.uz/login/
https://xannaofficial.uz/api/tariffs/1/purchase/
```

❌ **WRONG:**
```
https://xannaofficial.uz/api/ai/categories    // Missing trailing slash
https://xannaofficial.uz/api/login            // Should be /login/
https://xannaofficial.uz/tariffs/1/purchase   // Missing /api/
```

### Authentication Flow

```
1. User registers → No tokens yet
2. User logs in → Receives access + refresh tokens
3. Store tokens in localStorage
4. Include access token in all protected requests
5. When access expires (401) → Use refresh token
6. Get new access token → Retry request
7. If refresh fails → Logout and redirect to login
```

### File Upload Tips

- Use `FormData` for file uploads
- Don't set `Content-Type` header manually (browser sets it)
- Include `Authorization` header separately
- Max file sizes: 5MB (profile), 10MB (story)

### Subscription Requirements

Protected endpoints (require subscription):
- `/api/ai/categories/`
- `/api/ai/quick-chat/{id}/`
- `/api/ai/story/`
- `/api/ai/story/history/`

Check subscription before accessing:
```javascript
const home = await api.getHome();
if (!home.has_subscription) {
  // Redirect to tariffs
  window.location.href = '/tariffs';
}
```

---

## Support

**Technical Issues:** Contact backend developer  
**API Base URL:** `https://xannaofficial.uz`  
**Documentation Version:** 1.0  
**Last Updated:** February 11, 2026

---

**END OF DOCUMENTATION**