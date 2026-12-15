from shared import IsOwnerOrReadOnly


class IsProfileOwnerOrReadOnly(IsOwnerOrReadOnly):
    owner_field = "user"
