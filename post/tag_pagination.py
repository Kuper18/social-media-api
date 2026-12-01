from shared import CursorPagination


class TagPagination(CursorPagination):
    ordering = "-name"
