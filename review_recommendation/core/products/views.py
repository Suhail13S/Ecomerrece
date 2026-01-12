from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Avg
from .models import UserProfile
from django.dispatch import receiver
from django.db.models.signals import post_save

from .models import Product, Review, Category, Order, OrderItem, Cart
from .utils import get_recommended_products, get_trending_products

from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse_lazy


# ---------------- AUTH ----------------
def user_login(request):
    if request.method == "POST":
        user = authenticate(
            username=request.POST['username'],
            password=request.POST['password']
        )
        if user:
            login(request, user)
            return redirect('dashboard')
    return render(request, 'login.html')


def register(request):
    if request.method == "POST":
        User.objects.create_user(
            username=request.POST['username'],
            password=request.POST['password']
        )
        return redirect('login')
    return render(request, 'register.html')



def user_logout(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect("login")

# ---------------- DASHBOARD ----------------
@login_required
def dashboard(request):
    return render(request, "dashboard.html", {
        "trending": get_trending_products(),
        "recommended": get_recommended_products(request.user)
    })


# ---------------- PROFILE ----------------
@login_required
def profile(request):
    profile = request.user.userprofile

    review_count = Review.objects.filter(user=request.user).count()
    order_count = Order.objects.filter(user=request.user).count()

    orders = (
        Order.objects
        .filter(user=request.user)
        .prefetch_related("items__product")
        .order_by("-created_at")
    )

    return render(request, "profile.html", {
        "profile": profile,
        "review_count": review_count,
        "order_count": order_count,
        "orders": orders
    })

@login_required
def edit_profile(request):
    profile = request.user.userprofile

    if request.method == "POST":
        if request.FILES.get("photo"):
            profile.photo = request.FILES["photo"]
            profile.save()
        return redirect("profile")

    return render(request, "edit_profile.html", {
        "profile": profile
    })


# ---------------- MY REVIEWS ----------------
@login_required
def my_reviews(request):
    """
    Show ONLY reviews written by the logged-in user
    """

    reviews = (
        Review.objects
        .filter(user=request.user)   # 🔴 THIS IS THE KEY
        .select_related("product")
        .order_by("-created_at")
    )

    return render(request, "my_reviews.html", {
        "reviews": reviews
    })


# ---------------- RECOMMENDED (NAVBAR + PAGE) ----------------
@login_required
def recommended(request):
    """
    Navbar 'Recommended' → THIS ONLY
    """
    return render(request, "recommended.html", {
        "recommended": get_recommended_products(request.user)
    })


# ---------------- TRENDING ----------------
@login_required
def trending(request):
    trending_products = get_trending_products(limit_per_category=3)
    return render(request, "trending.html", {
        "trending": trending_products
    })
# ---------------- SEARCH ----------------
@login_required
def search(request):
    query = request.GET.get('q')
    products = Product.objects.filter(
        name__icontains=query, is_active=True
    ) if query else []

    return render(request, 'search_results.html', {
        'products': products
    })


# ---------------- PRODUCT LIST ----------------
@login_required
def product_list(request):
    category_id = request.GET.get('category')
    search_query = request.GET.get('q')

    products = Product.objects.filter(is_active=True)

    if category_id:
        products = products.filter(category_id=category_id)
    if search_query:
        products = products.filter(name__icontains=search_query)

    return render(request, 'product_list.html', {
        'products': products,
        'categories': Category.objects.all(),
        'selected_category': category_id
    })


# ---------------- PRODUCT DETAIL + REVIEW ADD ----------------
@login_required
def product_detail(request, id):
    product = get_object_or_404(Product, id=id, is_active=True)

    # 🔴 Check if THIS user has reviewed THIS product
    user_review = Review.objects.filter(
        product=product,
        user=request.user
    ).first()

    # 🔴 IMPORTANT: DEFAULT reviews EMPTY
    reviews = Review.objects.none()

    # ✅ Only AFTER user reviews → show all reviews
    if user_review:
        reviews = Review.objects.filter(
            product=product
        ).select_related("user").order_by("-created_at")

    if request.method == "POST":
        Review.objects.update_or_create(
            product=product,
            user=request.user,
            defaults={
                "rating": int(request.POST["rating"]),
                "comment": request.POST["comment"]
            }
        )
        return redirect("product_detail", id=product.id)

    return render(request, "product_detail.html", {
        "product": product,
        "reviews": reviews,
        "user_review": user_review
    })

def about(request):
    return render(request, 'about.html')


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart, created = Cart.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        cart.quantity += 1
        cart.save()

    # 🔥 BUY NOW FLOW
    if request.GET.get("buy") == "1":
        return redirect("payment")

    return redirect("cart")

@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(
        user=request.user
    ).select_related("product")

    total = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    return render(request, "cart.html", {
        "cart_items": cart_items,
        "total": total
    })

@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return redirect("cart")

    total = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    # ✅ CREATE ORDER (NO is_paid)
    order = Order.objects.create(
        user=request.user,
        total_amount=total,
        status="PLACED"   # dummy payment success
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

    cart_items.delete()  # clear cart

    return redirect("profile")


@login_required
def remove_from_cart(request, product_id):
    Cart.objects.filter(
        user=request.user,
        product_id=product_id
    ).delete()

    return redirect("cart")

@login_required
def update_cart_quantity(request, product_id, action):
    cart = get_object_or_404(
        Cart,
        user=request.user,
        product_id=product_id
    )

    if action == "increase":
        cart.quantity += 1
        cart.save()

    elif action == "decrease":
        if cart.quantity > 1:
            cart.quantity -= 1
            cart.save()
        else:
            cart.delete()

    return redirect("cart")

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status == "PLACED":
        order.status = "CANCELLED"
        order.save()

    messages.warning(request, "Order cancelled successfully")
    return redirect("my_orders")


@login_required
def request_return(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
        status="DELIVERED"
    )

    order.status = "RETURN_REQUESTED"
    order.save()

    return redirect("profile")

@login_required
def approve_return(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        status="RETURN_REQUESTED"
    )

    order.status = "RETURNED"
    order.save()

    return redirect("profile")

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@login_required
def change_username(request):
    if request.method == "POST":
        new_username = request.POST.get("username")

        if User.objects.filter(username=new_username).exists():
            messages.error(request, "Username already taken")
        else:
            request.user.username = new_username
            request.user.save()
            messages.success(request, "Username updated successfully")
            return redirect("profile")

    return render(request, "change_username.html")


class CustomPasswordChangeView(PasswordChangeView):
    template_name = "change_password.html"
    success_url = reverse_lazy("profile")

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, "order_detail.html", {
        "order": order
    })

@login_required
def order_history(request):
    orders = (
        Order.objects
        .filter(user=request.user)
        .prefetch_related("items__product")
        .order_by("-created_at")
    )

    return render(request, "order_history.html", {
        "orders": orders
    })


@login_required
def payment(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return redirect("cart")

    total = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    if request.method == "POST":
        payment_method = request.POST.get("method")

        # 🧪 Dummy success (always success)
        order = Order.objects.create(
            user=request.user,
            total_amount=total,
            status="PLACED"
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        cart_items.delete()
        return redirect("payment_success", order_id=order.id)

    return render(request, "payment.html", {
        "cart_items": cart_items,
        "total": total
    })

@login_required
def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "payment_success.html", {
        "order": order
    })

@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    return redirect("my_reviews")

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status == "PLACED":
        order.status = "CANCELLED"
        order.save()

    return redirect("profile")

@login_required
def edit_review(request, review_id):
    review = get_object_or_404(
        Review,
        id=review_id,
        user=request.user
    )

    if request.method == "POST":
        review.rating = int(request.POST.get("rating"))
        review.comment = request.POST.get("comment")
        review.save()

        return redirect("my_reviews")

    return render(request, "edit_review.html", {
        "review": review
    })

@login_required
def my_orders_page(request):
    orders = (
        Order.objects
        .filter(user=request.user)
        .prefetch_related("items__product")
        .order_by("-created_at")
    )
    return render(request, "my_orders.html", {"orders": orders})


@login_required
def order_detail_inline(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, "order_detail.html", {
        "order": order
    })
