from rest_framework import mixins
from rest_framework.filters import SearchFilter
from rest_framework.viewsets import GenericViewSet

from post.models import Tag
from post.serializers import TagSerializer
from post.tag_pagination import TagPagination


class TagViewSet(
    mixins.ListModelMixin,
    GenericViewSet,
):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    pagination_class = TagPagination
    filter_backends = (SearchFilter,)
    search_fields = ("name",)
