from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="StaffFaceEmbedding",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("embedding_data", models.BinaryField(verbose_name="Yuz embedding (binary)")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan vaqt")),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="face_embeddings",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="Xodim",
                    ),
                ),
            ],
            options={
                "verbose_name": "Yuz ma'lumoti",
                "verbose_name_plural": "Yuz ma'lumotlari",
                "ordering": ["-created_at"],
            },
        ),
    ]
