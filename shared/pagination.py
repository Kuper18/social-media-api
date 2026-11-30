from rest_framework import pagination


class CustomCursorPagination(pagination.CursorPagination):
    page_size = 10
    max_page_size = 100
    ordering = "-created_at"
