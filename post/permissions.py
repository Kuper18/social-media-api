from shared import IsOwnerOrReadOnly


class IsPostOwnerOrReadOnly(IsOwnerOrReadOnly):
    owner_field = "author"
