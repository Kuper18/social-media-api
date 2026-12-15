from shared import IsOwnerOrReadOnly


class IsCommentOwnerOrReadOnly(IsOwnerOrReadOnly):
    owner_field = "author"
