from django.db.models import Avg, Count
from .models import Product, Review, Category


def get_recommended_products(user, limit=20):
    """
    Recommend products based on ALL categories
    of products reviewed by the user.

    Example:
    User reviewed:
    - Electronics product
    - Fashion product
    - Beauty product

    ➜ Recommend products from ALL these categories
    """

    # 1️⃣ Get all reviews by this user
    user_reviews = Review.objects.filter(user=user)

    # ❌ No reviews → no recommendations
    if not user_reviews.exists():
        return Product.objects.none()

    # 2️⃣ Get ALL categories of reviewed products
    interested_category_ids = (
        user_reviews
        .values_list("product__category_id", flat=True)
        .distinct()
    )

    # 3️⃣ Get products already reviewed by user
    reviewed_product_ids = (
        user_reviews
        .values_list("product_id", flat=True)
    )

    # 4️⃣ Recommend products from ALL those categories
    recommended_products = (
        Product.objects
        .filter(
            category_id__in=interested_category_ids,
            is_active=True
        )
        .exclude(id__in=reviewed_product_ids)
        .annotate(
            avg_rating=Avg("reviews__rating"),
            review_count=Count("reviews")
        )
        .order_by(
            "-review_count",   # popular first
            "-avg_rating",     # quality
            "-created_at"
        )[:limit]
    )

    return recommended_products


# --------------------------------------------------

def get_trending_products(limit_per_category=3):
    """
    Trending products:
    → Each category contributes top N products
    """

    trending_products = []

    categories = Category.objects.all()

    for category in categories:
        products = (
            Product.objects
            .filter(category=category, is_active=True)
            .annotate(
                avg_rating=Avg("reviews__rating"),
                review_count=Count("reviews")
            )
            .filter(review_count__gte=1)
            .order_by("-review_count", "-avg_rating")[:limit_per_category]
        )

        trending_products.extend(products)

    return trending_products