from django.contrib import admin
from django.utils.html import mark_safe
from .models import Category, Product, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "category",
        "price",
        "is_active",
    )
    list_filter = ("category", "is_active")
    search_fields = ("name",)
    ordering = ("id",)

    readonly_fields = ("image_preview",)

    fieldsets = (
        ("Basic Info", {
            "fields": ("name", "category", "price", "description")
        }),
        ("Product Image", {
            "fields": ("image", "image_preview")
        }),
        ("Status", {
            "fields": ("is_active",)
        }),
    )

    def image_preview(self, obj):
        if obj.image:
            return mark_safe(
                f'<img src="{obj.image.url}" width="150" style="border-radius:6px;" />'
            )
        return "No Image Uploaded"

    image_preview.short_description = "Image Preview"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "is_approved")
    list_filter = ("rating", "is_approved")
    search_fields = ("product__name", "user__username")
