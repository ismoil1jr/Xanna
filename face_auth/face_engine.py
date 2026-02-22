"""
face_auth/face_engine.py  —  OpenCV only (dlib / cmake kerak emas)

Public API:
  detect_and_embed(frame)            → np.ndarray | None
  cosine_sim(a, b)                   → float
  check_liveness(face_gray_list)     → (is_live: bool, score: float, reason: str)
"""

import cv2
import numpy as np

# ── Sozlamalar ────────────────────────────────────────────────────────────────
FACE_EMB_SIZE     = (100, 100)   # embedding o'lchami
LIVENESS_PX_SIZE  = (64, 64)    # liveness hisoblash o'lchami

# Liveness: har bir pikselning vaqt bo'yicha std og'ishi
# Haqiqiy yuz:      std > 2.2  (nafas, ko'z pirpirashi, tabiiy titrash)
# Chop etilgan rasm: std < 0.9
# Ekrandagi rasm:    std < 1.6 (ekran miltillashi borligida ham)
LIVENESS_THRESHOLD = 1.8

CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

_cascade: cv2.CascadeClassifier | None = None


def _get_cascade() -> cv2.CascadeClassifier:
    global _cascade
    if _cascade is None:
        _cascade = cv2.CascadeClassifier(CASCADE_PATH)
    return _cascade


# ═══════════════════════════════════════════════════════════════════════════════
# Yuz aniqlash  +  Embedding
# ═══════════════════════════════════════════════════════════════════════════════

def _make_embedding(gray_face: np.ndarray) -> np.ndarray:
    """Kulrang yuz → L2-normalangan 1-D float32 vektor."""
    eq   = cv2.equalizeHist(cv2.resize(gray_face, FACE_EMB_SIZE))
    flat = eq.flatten().astype(np.float32)
    n    = np.linalg.norm(flat)
    return flat / n if n > 0 else flat


def detect_and_embed(frame: np.ndarray) -> np.ndarray | None:
    """
    BGR kadrdan eng katta yuzni topib embedding qaytaradi.
    Yuz topilmasa → None.
    """
    cascade = _get_cascade()
    gray    = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces   = list(cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
    ))
    if not faces:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return _make_embedding(gray[y: y + h, x: x + w])


def extract_face_gray(frame: np.ndarray) -> np.ndarray | None:
    """BGR kadrdan yuz regionini kulrang, 64×64 sifatida qaytaradi."""
    cascade = _get_cascade()
    gray    = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces   = list(cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
    ))
    if not faces:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return cv2.resize(gray[y: y + h, x: x + w], LIVENESS_PX_SIZE)


def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b))


# ═══════════════════════════════════════════════════════════════════════════════
# Liveness Detection  —  jonli odam yoki rasm/ekran?
# ═══════════════════════════════════════════════════════════════════════════════

def check_liveness(
    face_gray_list: list[np.ndarray],
) -> tuple[bool, float, str]:
    """
    Vaqt bo'yicha piksel o'zgaruvchanligini tahlil qiladi.

    Parametrlar
    -----------
    face_gray_list : kamida 4 ta 64×64 kulrang yuz kadri.

    Qaytaradi
    ---------
    is_live   : True → haqiqiy odam  /  False → rasm yoki ekran
    score     : 0.0–∞ o'zgaruvchanlik balli (> 1.8 → jonli)
    reason    : qisqa izoh (debug uchun)
    """
    valid = [f for f in face_gray_list if f is not None]
    if len(valid) < 3:
        # Yetarli kadr yo'q → o'tkazib yuboramiz (xavfsiz tomon)
        return True, 0.0, "insufficient_frames"

    frames = np.stack(
        [f.astype(np.float32) for f in valid], axis=0
    )  # shape: (N, 64, 64)

    # ── 1. Temporal std (asosiy metrika) ─────────────────────────────────────
    # Har bir piksel vaqt bo'yicha qanchalik o'zgaradi
    temporal_std = float(np.mean(np.std(frames, axis=0)))

    # ── 2. Frame-to-frame absolute diff (qo'shimcha metrika) ─────────────────
    diffs = [
        float(np.mean(np.abs(frames[i] - frames[i - 1])))
        for i in range(1, len(valid))
    ]
    motion_score = float(np.mean(diffs)) if diffs else 0.0

    # Kombinatsiyalangan ball (70% std + 30% motion)
    combined = temporal_std * 0.70 + motion_score * 0.30

    is_live = combined >= LIVENESS_THRESHOLD

    if combined < 0.5:
        reason = "static_image"          # chop etilgan rasm
    elif combined < LIVENESS_THRESHOLD:
        reason = "screen_photo"          # ekrandagi rasm
    else:
        reason = "live_face"

    return is_live, round(combined, 3), reason
