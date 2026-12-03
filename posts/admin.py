from django.contrib import admin
from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "category", "created_at"]
    list_filter = ["category", "created_at"]
    search_fields = ["title", "content", "author__username"]
    readonly_fields = ["slug", "created_at", "updated_at"]
