from django.urls import include, path
from rest_framework import routers

from post.views import PostViewSet

router = routers.DefaultRouter()
router.register("posts", PostViewSet)

urlpatterns = (path("", include(router.urls)),)

app_name = "post"
