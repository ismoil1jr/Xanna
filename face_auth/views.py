"""
face_auth/views.py

7 kadr protokoli:
  - Barcha 7 kadr  → liveness tekshirish  (rasm/ekran hujumini bloklash)
  - Oxirgi 3 kadr  → yuz taqqoslash       (aniqlik uchun eng yaxshi kadrlar)

FaceLoginView   — POST /face-auth/login/
FaceEnrollView  — GET|POST|DELETE /face-auth/enroll/
"""

import base64
import json

import cv2
import numpy as np
from django.contrib.auth import get_user_model, login
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from .face_engine import (
    check_liveness,
    cosine_sim,
    detect_and_embed,
    extract_face_gray,
)
from .models import StaffFaceEmbedding

# ── Sozlamalar ────────────────────────────────────────────────────────────────
TOTAL_FRAMES    = 7      # mijoz yuboradigan kadrlar soni
RECOG_FRAMES    = 3      # oxirgi N ta kadr → face recognition
AVG_THRESHOLD   = 0.82   # o'rtacha o'xshashlik chegarasi
MIN_THRESHOLD   = 0.76   # minimal kadr chegarasi
MIN_FRAMES_OK   = 2      # kamida to'g'ri kadrlar soni

User = get_user_model()


# ── Yordamchi ─────────────────────────────────────────────────────────────────

def _decode_frame(b64: str) -> np.ndarray | None:
    if "," in b64:
        b64 = b64.split(",", 1)[1]
    try:
        arr   = np.frombuffer(base64.b64decode(b64), np.uint8)
        frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return frame
    except Exception:
        return None


def _best_match(emb: np.ndarray, records) -> tuple:
    best_score, best_user = 0.0, None
    for rec in records:
        score = cosine_sim(emb, rec.get_embedding())
        if score > best_score:
            best_score, best_user = score, rec.user
    return best_user, best_score


# ═══════════════════════════════════════════════════════════════════════════════
# 1. Yuz bilan login
# ═══════════════════════════════════════════════════════════════════════════════

@method_decorator(csrf_exempt, name="dispatch")
class FaceLoginView(View):
    """
    POST /face-auth/login/

    Body:
    {
        "images": ["<b64_1>", ..., "<b64_7>"]   ← 7 ta kadr
    }

    Muvaffaqiyatli:
    { "success": true, "user": "Ism", "avg_score": 0.91, "redirect": "/admin/" }

    Xato:
    { "success": false, "error": "...", "code": "liveness_fail|no_face|unrecognized" }
    """

    def post(self, request):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"success": False, "error": "JSON noto'g'ri", "code": "bad_request"}, status=400)

        images = data.get("images", [])
        if len(images) < 3:
            return JsonResponse({"success": False, "error": "Yetarli kadr yuborilmadi", "code": "bad_request"}, status=400)

        # ── 1. Kadrlarni dekodlash ─────────────────────────────────────────
        frames = [_decode_frame(b) for b in images[:TOTAL_FRAMES]]
        valid_frames = [f for f in frames if f is not None]

        if len(valid_frames) < 3:
            return JsonResponse({"success": False, "error": "Rasmlar o'qilmadi", "code": "decode_error"})

        # ── 2. LIVENESS TEKSHIRISH ─────────────────────────────────────────
        # Barcha kadrlardan yuz regionini ajratamiz
        face_gray_list = [extract_face_gray(f) for f in valid_frames]
        face_found_count = sum(1 for f in face_gray_list if f is not None)

        if face_found_count < 3:
            return JsonResponse({
                "success": False,
                "error":   "Yuz aniqlanmadi. Kameraga to'g'ri qarang, yaxshi yorug'lik kerak.",
                "code":    "no_face",
            })

        is_live, liveness_score, liveness_reason = check_liveness(
            [f for f in face_gray_list if f is not None]
        )

        if not is_live:
            if liveness_reason == "static_image":
                msg = "Haqiqiy yuz emas! Chop etilgan rasm yoki ekran aniqlandi."
            else:
                msg = "Jonli odam aniqlanmadi. Ekrandagi rasmlar bilan kirish mumkin emas."
            return JsonResponse({
                "success": False,
                "error":   msg,
                "code":    "liveness_fail",
                "liveness_score": liveness_score,
            })

        # ── 3. Bazadan embeddinglar ────────────────────────────────────────
        all_records = list(StaffFaceEmbedding.objects.select_related("user").all())
        if not all_records:
            return JsonResponse({
                "success": False,
                "error":   "Bazada yuz ma'lumoti yo'q. Avval admin panelda yuz qo'shing.",
                "code":    "empty_db",
            })

        # ── 4. Oxirgi kadrlar bilan yuz taqqoslash ─────────────────────────
        recog_frames = valid_frames[-RECOG_FRAMES:]
        frame_results = []

        for frame in recog_frames:
            emb = detect_and_embed(frame)
            if emb is None:
                continue
            user, score = _best_match(emb, all_records)
            if user:
                frame_results.append((user, score))

        if not frame_results:
            return JsonResponse({
                "success": False,
                "error":   "Yuz tanilmadi. Namunalar yetarli emas yoki yoritish yomon.",
                "code":    "unrecognized",
            })

        # ── 5. Qaror: bir xil odamga mos kelishini tekshirish ──────────────
        from collections import Counter
        user_votes = Counter(u.id for u, _ in frame_results)
        top_uid, top_count = user_votes.most_common(1)[0]
        matched_user = next(u for u, _ in frame_results if u.id == top_uid)

        user_scores = [s for u, s in frame_results if u.id == top_uid]
        avg_score   = sum(user_scores) / len(user_scores)
        ok_count    = sum(1 for s in user_scores if s >= MIN_THRESHOLD)

        if avg_score < AVG_THRESHOLD:
            return JsonResponse({
                "success": False,
                "error":   f"Yuz aniq tanilmadi (ball: {avg_score:.0%}). "
                           f"Yaxshiroq yorug'likda qayta urinib ko'ring.",
                "code":    "low_score",
                "avg_score": round(avg_score, 3),
            })

        if ok_count < MIN_FRAMES_OK:
            return JsonResponse({
                "success": False,
                "error":   "Yuz barqaror tanilmadi. Kameraga harakatsiz qarang.",
                "code":    "unstable",
            })

        # ── 6. Ruxsatlarni tekshirish ──────────────────────────────────────
        if not matched_user.is_active:
            return JsonResponse({"success": False, "error": "Akkaunt faol emas.", "code": "inactive"})
        if not matched_user.is_staff:
            return JsonResponse({"success": False, "error": "Admin ruxsati yo'q.", "code": "no_permission"})

        # ── 7. ✅ Django sessioniga kirish ────────────────────────────────
        matched_user.backend = "django.contrib.auth.backends.ModelBackend"
        login(request, matched_user)

        return JsonResponse({
            "success":        True,
            "user":           matched_user.get_full_name() or str(matched_user),
            "avg_score":      round(avg_score, 3),
            "liveness_score": liveness_score,
            "redirect":       "/admin/",
        })


# ═══════════════════════════════════════════════════════════════════════════════
# 2. Yuz qo'shish (backup URL — asosiy admin panel ichida)
# ═══════════════════════════════════════════════════════════════════════════════

class FaceEnrollView(View):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return JsonResponse({"success": False, "error": "Ruxsat yo'q"}, status=403)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        count = StaffFaceEmbedding.objects.filter(user=request.user).count()
        return render(request, "admin/face_enroll.html", {
            "current_count": count,
            "enroll_user":   request.user,
        })

    @method_decorator(csrf_exempt)
    def post(self, request):
        try:
            data  = json.loads(request.body)
            b64   = data.get("image", "")
            if not b64:
                return JsonResponse({"success": False, "error": "Rasm yuborilmadi"})
            frame = _decode_frame(b64)
            if frame is None:
                return JsonResponse({"success": False, "error": "Rasm o'qilmadi"})
            emb = detect_and_embed(frame)
            if emb is None:
                return JsonResponse({"success": False, "error": "Yuz topilmadi"})
            obj = StaffFaceEmbedding(user=request.user)
            obj.embedding_data = StaffFaceEmbedding.encode(emb)
            obj.save()
            count = StaffFaceEmbedding.objects.filter(user=request.user).count()
            return JsonResponse({"success": True, "message": f"Saqlandi. Jami: {count} ta", "count": count})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    @method_decorator(csrf_exempt)
    def delete(self, request):
        deleted, _ = StaffFaceEmbedding.objects.filter(user=request.user).delete()
        return JsonResponse({"success": True, "deleted": deleted})
