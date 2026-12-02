from django_filters import FilterSet, NumberFilter

from comment.models import Comment


class CommentFilter(FilterSet):
    post = NumberFilter(
        field_name="post__id",
        lookup_expr="exact",
        required=True,
    )

    class Meta:
        model = Comment
        fields = ("post",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.request and self.request.method != "GET":
            self.filters["post"].extra["required"] = False
