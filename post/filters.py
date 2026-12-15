from django_filters import BaseInFilter, CharFilter, FilterSet

from post.models import Post


class NumberInFilter(BaseInFilter, CharFilter):
    pass


class PostFilter(FilterSet):
    title = CharFilter(lookup_expr="icontains")
    tags = NumberInFilter(field_name="tags__id", lookup_expr="in")

    class Meta:
        model = Post
        fields = ("title", "tags")
