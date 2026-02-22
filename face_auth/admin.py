"""
face_auth/admin.py

Admin panel ichida to'liq yuz boshqaruvi:
  - Ro'yxat: har bir staff uchun namuna soni + progress
  - Qo'shish: webcam orqali namuna olish (get_urls → enroll_page)
  - O'chirish: tanlangan yozuvlar + butun foydalanuvchi namunalarini o'chirish
  - JSON view'lar: AJAX orqali namuna saqlash / o'chirish
"""

import base64
import json

import cv2
import numpy as np
from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path
from django.utils.html import format_html
from django.views.decorators.csrf import csrf_exempt

from .face_engine import detect_and_embed
from .models import StaffFaceEmbedding

User = get_user_model()

RECOMMENDED_SAMPLES = 8   # tavsiya etilgan minimal namuna soni


# ═══════════════════════════════════════════════════════════════════════════════
# Admin
# ═══════════════════════════════════════════════════════════════════════════════

@admin.register(StaffFaceEmbedding)
class StaffFaceEmbeddingAdmin(admin.ModelAdmin):
    # Jazzmin uchun custom changelist template
    change_list_template = "admin/face_auth/stafffaceembedding/change_list.html"

    list_display    = ("user_full_name", "created_at", "delete_one_btn")
    list_filter     = ("user",)
    readonly_fields = ("user", "created_at")
    ordering        = ("-created_at",)
    actions         = ["delete_selected_samples"]

    # ── Ro'yxat ustunlari ────────────────────────────────────────────────────

    @admin.display(description="Xodim", ordering="user__first_name")
    def user_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.phone_number

    @admin.display(description="O'chirish")
    def delete_one_btn(self, obj):
        url = f"/admin/face_auth/stafffaceembedding/{obj.pk}/delete/"
        return format_html(
            '<a class="button" style="background:#dc3545;color:#fff;padding:3px 10px;'
            'border-radius:4px;font-size:12px;text-decoration:none" href="{}">O\'chirish</a>',
            url
        )

    # ── Custom URL'lar ────────────────────────────────────────────────────────

    def get_urls(self):
        custom = [
            path(
                "enroll/",
                self.admin_site.admin_view(self.enroll_page),
                name="face_auth_enroll",
            ),
            path(
                "enroll/save/",
                self.admin_site.admin_view(
                    csrf_exempt(self.enroll_save)
                ),
                name="face_auth_enroll_save",
            ),
            path(
                "delete-user-faces/",
                self.admin_site.admin_view(
                    csrf_exempt(self.delete_user_faces)
                ),
                name="face_auth_delete_user_faces",
            ),
        ]
        return custom + super().get_urls()

    # ── Changelist konteksti ──────────────────────────────────────────────────

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}

        # Har bir staff uchun namuna soni
        staff_users = (
            User.objects.filter(is_staff=True)
            .annotate(sample_count=Count("face_embeddings"))
            .order_by("first_name", "last_name")
        )
        extra_context["staff_summary"] = [
            {
                "user":          u,
                "count":         u.sample_count,
                "pct":           min(100, int(u.sample_count / RECOMMENDED_SAMPLES * 100)),
                "recommended":   RECOMMENDED_SAMPLES,
            }
            for u in staff_users
        ]
        extra_context["total_samples"] = StaffFaceEmbedding.objects.count()
        return super().changelist_view(request, extra_context=extra_context)

    # ── Ruxsatlar ─────────────────────────────────────────────────────────────

    def has_add_permission(self, request):
        return False       # faqat webcam orqali qo'shiladi

    def has_change_permission(self, request, obj=None):
        return False

    # ── Amal: tanlangan namunalarni o'chirish ─────────────────────────────────

    @admin.action(description="Tanlangan namunalarni o'chirish")
    def delete_selected_samples(self, request, queryset):
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f"{count} ta namuna o'chirildi.", messages.SUCCESS)

    # ══════════════════════════════════════════════════════════════════════════
    # CUSTOM VIEW 1 — Enrollment sahifasi
    # ══════════════════════════════════════════════════════════════════════════

    def enroll_page(self, request):
        """GET /admin/face_auth/stafffaceembedding/enroll/"""
        # Foydalanuvchi tanlovi (query param: ?user_id=N)
        selected_id = request.GET.get("user_id")

        staff_users = (
            User.objects.filter(is_staff=True)
            .annotate(sample_count=Count("face_embeddings"))
            .order_by("first_name", "last_name")
        )

        selected_user = None
        if selected_id:
            try:
                selected_user = staff_users.get(id=selected_id)
            except User.DoesNotExist:
                pass

        if not selected_user and staff_users.exists():
            selected_user = staff_users.first()

        context = {
            **self.admin_site.each_context(request),
            "title":            "Yuz Qo'shish",
            "opts":             self.model._meta,
            "staff_users":      staff_users,
            "selected_user":    selected_user,
            "current_count":    (
                StaffFaceEmbedding.objects.filter(user=selected_user).count()
                if selected_user else 0
            ),
            "recommended":      RECOMMENDED_SAMPLES,
        }
        return render(request, "admin/face_auth/enroll.html", context)

    # ══════════════════════════════════════════════════════════════════════════
    # CUSTOM VIEW 2 — Namuna saqlash (AJAX POST)
    # ══════════════════════════════════════════════════════════════════════════

    def enroll_save(self, request):
        """POST /admin/face_auth/stafffaceembedding/enroll/save/"""
        if request.method != "POST":
            return JsonResponse({"success": False, "error": "POST kerak"}, status=405)

        try:
            data    = json.loads(request.body)
            b64     = data.get("image", "")
            user_id = data.get("user_id")

            if not b64 or not user_id:
                return JsonResponse({"success": False, "error": "image va user_id kerak"})

            target_user = get_object_or_404(User, id=user_id, is_staff=True)

            # base64 → frame
            raw = b64.split(",", 1)[1] if "," in b64 else b64
            arr = np.frombuffer(base64.b64decode(raw), np.uint8)
            frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if frame is None:
                return JsonResponse({"success": False, "error": "Rasm o'qilmadi"})

            # Yuz aniqlash
            emb = detect_and_embed(frame)
            if emb is None:
                return JsonResponse({"success": False, "error": "Yuz topilmadi — kameraga to'g'ri qarang"})

            # Saqlash
            obj = StaffFaceEmbedding(user=target_user)
            obj.embedding_data = StaffFaceEmbedding.encode(emb)
            obj.save()

            count = StaffFaceEmbedding.objects.filter(user=target_user).count()
            return JsonResponse({
                "success": True,
                "message": f"Namuna saqlandi! Jami: {count} ta",
                "count":   count,
            })

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    # ══════════════════════════════════════════════════════════════════════════
    # CUSTOM VIEW 3 — Foydalanuvchi yuzlarini tozalash (AJAX POST)
    # ══════════════════════════════════════════════════════════════════════════

    def delete_user_faces(self, request):
        """POST /admin/face_auth/stafffaceembedding/delete-user-faces/"""
        if request.method != "POST":
            return JsonResponse({"success": False, "error": "POST kerak"}, status=405)

        try:
            data    = json.loads(request.body)
            user_id = data.get("user_id")

            if not user_id:
                return JsonResponse({"success": False, "error": "user_id kerak"})

            target_user = get_object_or_404(User, id=user_id)
            deleted, _  = StaffFaceEmbedding.objects.filter(user=target_user).delete()

            return JsonResponse({
                "success": True,
                "deleted": deleted,
                "message": f"{deleted} ta namuna o'chirildi",
            })

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)
