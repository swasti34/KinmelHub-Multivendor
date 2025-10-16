from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.urls import path
from django.template.response import TemplateResponse
from django.db.models import Count, Sum
from accounts.models import SellerProfile

from .models import (
    
    OfferProduct,
    Category,
    SubCategory,
    Product,
    Brand,
    Rating,
    Order,
    OrderItem
)

# ========================
# Admin Site Customization
# ========================
admin.site.site_header = "Admin Panel"
admin.site.site_title = "Admin Dashboard"

# ========================
# Custom User Admin
# ========================
User = get_user_model()

@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name", "email")}),
        (_("Permissions"), {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    list_display = ("username", "email", "first_name", "last_name", "is_staff", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("username", "first_name", "last_name", "email")
    ordering = ("username",)
    list_per_page = 20

# ========================
# Seller Profile Admin
# ========================
@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ("shopname", "user", "phone", "address")
    search_fields = ("shopname", "user__username", "phone")
    list_filter = ("shopname",)
    list_per_page = 20

# ========================
# Other Model Admins
# ========================
@admin.register(OfferProduct)
class OfferProductAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "image")
    search_fields = ("title",)
    list_filter = ("price",)
    list_per_page = 20

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("title",)
    search_fields = ("title",)
    list_per_page = 20

@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "category")
    list_filter = ("category",)
    search_fields = ("title", "category__title")
    list_per_page = 20

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("title",)
    search_fields = ("title",)
    list_per_page = 20

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name", "category", "subcategory", "brand",
        "mark_price", "discount_percent", "price",
        "availability", "sold_count", "purchase_count", "is_deleted", "created_at"
    )
    list_filter = ("category", "subcategory", "brand", "is_deleted")
    search_fields = ("name", "brand__title", "category__title", "subcategory__title")
    readonly_fields = ("price", "sold_count", "created_at", "purchase_count")
    ordering = ("-purchase_count",)
    autocomplete_fields = ("category", "subcategory", "brand", "seller")
    list_per_page = 20

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "phone", "address", "ispay", "total", "date")
    list_filter = ("ispay", "date")
    search_fields = ("user__username", "phone", "address")
    list_per_page = 20

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity")
    list_filter = ("order", "product")
    search_fields = ("product__name", "order__id")
    list_per_page = 20

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "order", "rating", "created")
    list_filter = ("rating", "created")
    search_fields = ("user__username", "product__name", "order__id")
    list_per_page = 20

# ========================
# Custom Admin Dashboard
# ========================

original_get_urls = admin.site.get_urls  # Save original URLs

def admin_dashboard_view(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count()

    # Product chart: purchase_count
    product_data = Product.objects.values("name").annotate(count=Sum("purchase_count"))
    product_names = [p["name"] for p in product_data]
    product_counts = [p["count"] for p in product_data]

    # Order chart
    order_data = Order.objects.values("date").annotate(total=Count("id"))
    order_dates = [o["date"].strftime("%Y-%m-%d") for o in order_data]
    order_totals = [o["total"] for o in order_data]

    # Seller summary
    seller_summary = (
        Product.objects
        .values("seller__username", "seller_id")
        .annotate(
            total_products=Count("id"),
            total_sold=Sum("sold_count"),
            total_purchase=Sum("purchase_count")
        )
    )

    context = {
        "title": "Admin Dashboard",
        "total_products": total_products,
        "total_orders": total_orders,
        "product_names": product_names,
        "product_counts": product_counts,
        "order_dates": order_dates,
        "order_totals": order_totals,
        "seller_summary": seller_summary,
    }

    return TemplateResponse(request, "admin/dashboard.html", context)

def get_custom_urls():
    urls = [
        path("admindashboard/", admin.site.admin_view(admin_dashboard_view), name="admindashboard"),
    ]
    return urls + original_get_urls()

admin.site.get_urls = get_custom_urls
