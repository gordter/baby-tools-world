from django.contrib import admin
from django.db.models import Count, QuerySet
from django.http import HttpRequest

from .models import Category, Comment, Product, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "average_rating",
        "rating_count",
        "display_tags",
        "created_at",
    )
    list_filter = ("category", "tags")
    list_select_related = ("category",)
    search_fields = ("name",)

    @admin.display(description="Tags")
    def display_tags(self, obj):
        return ", ".join(tag.name for tag in obj.tags.all())


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "guest_name", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("guest_name", "guest_email", "text", "user__username")


# New Tag Section, sortable by "Name", "Product Count" and "Created at"
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Admin list of tags, sortable by name, number of products and creation date."""

    list_display = ("name", "product_count", "created_at")
    list_filter = ("created_at",)
    search_fields = ("name",)
    ordering = ("name",)

    def get_queryset(self, request: HttpRequest) -> QuerySet[Tag]:
        """Load the tags together with the number of products each one is attached to.

        Args:
            request (HttpRequest): The current admin request.

        Returns:
            QuerySet[Tag]: All tags, each annotated with `_product_count`.
        """
        return super().get_queryset(request).annotate(_product_count=Count("products"))

    @admin.display(description="Product Count", ordering="_product_count")
    def product_count(self, obj: Tag) -> int:
        """Return the number of products for the "Product Count" column.

        Args:
            obj (Tag): The tag shown in the current row, annotated by `get_queryset`.

        Returns:
            int: The number of products that have this tag.
        """
        count: int = getattr(obj, "_product_count", 0)
        return count
