from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('products/', views.product_list, name='product_list'),
    path('products/<int:id>/', views.product_detail, name='product_detail'),

    path('profile/', views.profile, name='profile'),
    path('my-reviews/', views.my_reviews, name='my_reviews'),
    path('recommended/', views.recommended, name='recommended'),
    path('trending/', views.trending, name='trending'),
    path('search/', views.search, name='search'),
    path('about/', views.about, name='about'),
    path("cart/", views.cart_view, name="cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/update/<int:product_id>/<str:action>/", views.update_cart_quantity, name="update_cart_quantity"),
    path("order/cancel/<int:order_id>/", views.cancel_order, name="cancel_order"),
    path("order/return/<int:order_id>/", views.request_return, name="request_return"),
    path("order/approve-return/<int:order_id>/", views.approve_return, name="approve_return"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("profile/change-username/", views.change_username, name="change_username"),
    path("profile/change-password/",views.CustomPasswordChangeView.as_view(),name="change_password"),
    path("payment/", views.payment, name="payment"),
    path("payment/success/<int:order_id>/", views.payment_success, name="payment_success"),
    path("review/<int:review_id>/delete/", views.delete_review, name="delete_review"),
    path("review/<int:review_id>/edit/", views.edit_review, name="edit_review"),
    path("orders/", views.my_orders_page, name="my_orders"),
    path("orders/<int:order_id>/", views.order_detail_inline, name="order_detail"),
    path("orders/<int:order_id>/cancel/", views.cancel_order, name="cancel_order"),
    path("orders/history/", views.order_history, name="order_history"),
]


