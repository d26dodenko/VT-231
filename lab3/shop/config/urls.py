from django.contrib import admin
from django.urls import path, re_path
from django.views.generic import TemplateView
from store import views

urlpatterns = [
    path("admin/", admin.site.urls),
    re_path(r"^api/users/(?P<action>register|login)$", views.account),
    path("api/users/logout", views.logout),
    path("api/products", views.products),
    path("api/products/<int:pk>", views.products),
    path("api/cart", views.cart),
    path("api/cart/add", views.add),
    path("api/cart/remove/<int:pk>", views.remove),
    path("api/orders/create", views.checkout),
    path("api/orders/get", views.orders),
    re_path(r"^(?!api/|admin/|assets/).*", TemplateView.as_view(template_name="index.html")),
]
