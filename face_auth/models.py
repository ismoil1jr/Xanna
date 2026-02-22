import pickle

import numpy as np
from django.conf import settings
from django.db import models


class StaffFaceEmbedding(models.Model):
    """
    Admin (staff) foydalanuvchilarning yuz embeddinglarini saqlaydi.

    Har bir foydalanuvchi uchun bir nechta namuna bo'lishi mumkin —
    tanishlik aniqligini oshirish uchun.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="face_embeddings",
        verbose_name="Xodim",
    )
    # L2-normalangan float32 numpy array — pickle orqali saqlanadi
    embedding_data = models.BinaryField(verbose_name="Yuz embedding (binary)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqt")

    class Meta:
        verbose_name = "Yuz ma'lumoti"
        verbose_name_plural = "Yuz ma'lumotlari"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.get_full_name()} — #{self.pk}"

    # ── Embedding yordamchi metodlar ─────────────────────────────────────────

    def get_embedding(self) -> np.ndarray:
        """DB dagi binary → numpy array."""
        return pickle.loads(bytes(self.embedding_data))

    @staticmethod
    def encode(emb: np.ndarray) -> bytes:
        """numpy array → DB uchun bytes."""
        return pickle.dumps(emb)
