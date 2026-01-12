from django.db.models import Count, Avg
from .models import Product, Review


def get_recommendations(user):
    liked = Review.objects.filter(
        user=user,
        rating__gte=4,
        is_approved=True
    )

    if not liked.exists():
        return Product.objects.filter(
            is_active=True
        ).order_by('-created_at')[:8]

    categories = [r.product.category for r in liked]

    return Product.objects.filter(
        category__in=categories,
        is_active=True
    ).exclude(
        reviews__user=user
    ).distinct()[:8]


def get_trending_products():
    return Product.objects.annotate(
        review_count=Count('reviews'),
        avg_rating=Avg('reviews__rating')
    ).filter(
        is_active=True
    ).order_by(
        '-review_count', '-avg_rating'
    )[:12]