from django.urls import path

from .views import FaceEnrollView, FaceLoginView

app_name = "face_auth"

urlpatterns = [
    path("login/",  FaceLoginView.as_view(),  name="face-login"),
    path("enroll/", FaceEnrollView.as_view(), name="face-enroll"),
]
