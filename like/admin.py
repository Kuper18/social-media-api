from django.contrib import admin

from like.models import PostLike


@admin.register(PostLike)
class PostLikeAdmin(admin.ModelAdmin):
    pass
