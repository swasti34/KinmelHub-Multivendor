from django.shortcuts import render,get_object_or_404,redirect
from .models import *
from django.db .models import Count
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from cart.cart import Cart
from django.contrib import messages
# Create your views here.
from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Count
from .models import Product, OfferProduct, Category, Brand


from .models import Product, Category, Brand, OfferProduct,SubCategory

from decimal import Decimal
from django.utils import timezone


from django.core.paginator import Paginator

from django.shortcuts import render
from .models import Product, OfferProduct, Category, Brand, Rating



def index(request):
    offer = OfferProduct.objects.all()
    threshold = 10  # Minimum purchase count for flash sale

    # Flash sale products (purchase_count >= threshold)
    flash_sale_products = Product.objects.filter(purchase_count__gte=threshold)

    # Determine max purchase count among flash sale products
    if flash_sale_products.exists():
        max_purchase_count = flash_sale_products.order_by('-purchase_count').first().purchase_count
    else:
        max_purchase_count = 1  # avoid division by zero

    # Flash sale price optimization function (popularity-based)
    def optimize_flash_sale_price(product, base_discount_percent=20, min_price_percent=50):
        """
        Adjust price based on product popularity:
        - More popular products get smaller discount
        - Less popular products get bigger discount
        """
        base = product.mark_price
        if base > 0:
            # Popularity factor (0 to 1)
            popularity_factor = product.purchase_count / max_purchase_count

            # Adjust discount based on popularity
            adjusted_discount = base_discount_percent * (1 - popularity_factor * 0.5)

            # Calculate new price
            new_price = base * (Decimal(100 - adjusted_discount) / 100)

            # Ensure price does not drop below minimum allowed
            min_price = base * Decimal(min_price_percent / 100)
            product.current_price = round(max(new_price, min_price), 2)

            # Save last update
            product.last_price_update = timezone.now()
            product.save()

    # Apply optimization and calculate stock_percent for progress bar
    for item in flash_sale_products:
        optimize_flash_sale_price(item)
        item.stock_percent = round((item.availability / item.total_quantity) * 100) if item.total_quantity else 0

    # --- Featured products and other context logic (unchanged) ---
    cateid = request.GET.get('category')
    brandid = request.GET.get('brand')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    cate = Category.objects.all()
    br = Brand.objects.annotate(product_count=Count('product'))

    featured_products_qs = Product.objects.all()
    if cateid and cateid != 'None':
        featured_products_qs = featured_products_qs.filter(subcategory=cateid)
    if brandid and brandid != 'None':
        featured_products_qs = featured_products_qs.filter(brand=brandid)

    try:
        if min_price:
            min_price_val = Decimal(min_price)
            featured_products_qs = featured_products_qs.filter(price__gte=min_price_val)
        if max_price:
            max_price_val = Decimal(max_price)
            featured_products_qs = featured_products_qs.filter(price__lte=max_price_val)
    except (InvalidOperation, ValueError):
        pass


    paginator = Paginator(featured_products_qs, 3)
    p_num = request.GET.get('page')
    data = paginator.get_page(p_num)
    total = data.paginator.num_pages

    seller_products = Product.objects.filter(seller__isnull=False, is_deleted=False).order_by('-created_at')[:8]
    five_star_ratings = Rating.objects.filter(rating=5)
    trending_deals = Product.objects.filter(id__in=five_star_ratings.values_list('product_id', flat=True).distinct())

    context = {
        'flash_sale_products': flash_sale_products,
        'offer': offer,
        'trending_deals': trending_deals,
        'cate': cate,
        'br': br,
        'data': data,
        'featured_products': featured_products_qs,
        'num': [i + 1 for i in range(total)],
        'selected_category': cateid,
        'selected_brand': brandid,
        'min_price': min_price,
        'max_price': max_price,
        'seller_products': seller_products,
    }

    return render(request, 'main/index.html', context)



def product_details(request,id):
    product=get_object_or_404(Product,id=id)
    return render(request,'main/product-details.html',{'product':product})
'''
Cart Session Page

'''



from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from .models import Product

def cart_add(request, product_id):
    if hasattr(request.user, 'sellerprofile'):
        messages.error(request, "Sellers are not allowed to add products to the cart.")
        return redirect("index")
    
    if request.user.is_superuser:
        messages.error(request, "Admin users are not allowed to add products to the cart.")
        return redirect("index")
    
    product = get_object_or_404(Product, id=product_id)
    cart = Cart(request)
    cart.add(product=product)
    messages.success(request, "Product added to cart.")
    next_url = request.GET.get('next', 'index')
    return redirect(next_url)





@login_required(login_url="log_in")
def item_clear(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.remove(product)
    return redirect("cart_detail")


@login_required(login_url="log_in")
def item_increment(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.add(product=product)
    return redirect("cart_detail")


@login_required(login_url="log_in")
def item_decrement(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.decrement(product=product)
    return redirect("cart_detail")


@login_required(login_url="log_in")
def cart_clear(request):
    cart = Cart(request)
    cart.clear()
    return redirect("cart_detail")


@login_required(login_url="log_in")
def cart_detail(request):
    return render(request, 'main/cart.html')


def contact(request):
    return render(request,'main/contact.html')




from django.shortcuts import render
from .models import Product
from accounts.models import CustomUser, SellerProfile
from geopy.geocoders import Nominatim
from math import radians, sin, cos, sqrt, asin

# Initialize geolocator
geolocator = Nominatim(user_agent="myapp", timeout=10)

# Haversine formula to calculate distance in km
def haversine(lat1, lon1, lat2, lon2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Earth radius in km
    return c * r

def allproduct(request):
    products_qs = Product.objects.filter(is_deleted=False).order_by('-id')

    # Default coordinates (fallback if user not logged in)
    user_lat = 27.585045
    user_lon = 85.516022

    if request.user.is_authenticated:
        user = request.user

        if user.latitude is not None and user.longitude is not None:
            user_lat = user.latitude
            user_lon = user.longitude
        elif user.address:
            # Try geocoding user address
            try:
                location = geolocator.geocode(user.address)
                if location:
                    user.latitude = location.latitude
                    user.longitude = location.longitude
                    user.save()
                    user_lat = user.latitude
                    user_lon = user.longitude
            except:
                pass  # fallback to default coordinates

    products_with_distance = []

    for product in products_qs:
        seller_profile = getattr(product.seller, 'sellerprofile', None)

        seller_lat = None
        seller_lon = None
        distance = None

        if seller_profile:
            seller_lat = seller_profile.latitude
            seller_lon = seller_profile.longitude

            # Geocode seller if coordinates missing
            if seller_lat is None or seller_lon is None:
                if seller_profile.address:
                    try:
                        location = geolocator.geocode(seller_profile.address)
                        if location:
                            seller_profile.latitude = location.latitude
                            seller_profile.longitude = location.longitude
                            seller_profile.save()
                            seller_lat = seller_profile.latitude
                            seller_lon = seller_profile.longitude
                    except:
                        pass

            # Calculate distance if both user and seller coordinates exist
            if seller_lat is not None and seller_lon is not None and user_lat is not None and user_lon is not None:
                distance = haversine(user_lat, user_lon, seller_lat, seller_lon)

        products_with_distance.append({'product': product, 'distance': distance})

    # Sort nearest first (optional)
    products_with_distance.sort(key=lambda x: x['distance'] if x['distance'] is not None else float('inf'))

    return render(request, 'main/allproduct.html', {
        'products': products_with_distance,
        'user_lat': user_lat,
        'user_lon': user_lon
    })



def blog(request):
    return render(request,'main/blog.html')

# views.py
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Product

def product_availability(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    total = product.total_quantity
    available = product.availability
    sold = total - available
    sold_percent = round((sold / total) * 100) if total > 0 else 0

    return JsonResponse({
        'sold_percent': sold_percent,
        'sold': sold,
        'total': total,
    })
def product_list(request):
    cateid = request.GET.get('category')
    brandid = request.GET.get('brand')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    cate = Category.objects.all()
    br = Brand.objects.annotate(product_count=Count('product'))

    products = Product.objects.all()

    if cateid:
        products = products.filter(subcategory=cateid)
    if brandid:
        products = products.filter(brand=brandid)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    paginator = Paginator(products, 6)
    page_num = request.GET.get('page')
    page_obj = paginator.get_page(page_num)

    context = {
        'products': page_obj,
        'cate': cate,
        'br': br,
        'num_pages': paginator.num_pages,
    }

    return render(request, 'main/product_list.html', context)

from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .models import Product  # adjust if your model name is different
from django.db.models import Sum
@login_required
def seller(request):
    query = request.GET.get('search', '')
    all_products = Product.objects.filter(seller=request.user,is_deleted=False)  # Filter by logged-in user
    total_orders = Order.objects.filter(order_items__product__seller=request.user).distinct().count()
    total_quantity = all_products.aggregate(Sum('total_quantity'))['total_quantity__sum'] or 0

    if query:
        all_products = all_products.filter(name__icontains=query)

    paginator = Paginator(all_products, 6)  # 6 products per page
    page_number = request.GET.get('page')
    page_products = paginator.get_page(page_number)

    context = {
        'products': page_products,
        'total_products': all_products.count(),
        'total_orders': request.user.orders.count() if hasattr(request.user, 'orders') else 0,
        'low_stock_count': all_products.filter(availability__lt=20).count(),
        'orders': request.user.orders.all() if hasattr(request.user, 'orders') else [], 
        'total_orders': total_orders, # adjust as per model
        'total_quantity': total_quantity,
    }
    return render(request, 'main/seller.html', context)










from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Category, SubCategory, Brand
from .form import ProductForm



from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .models import Category, SubCategory, Brand


@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)

            # Handle new Category
            new_category = form.cleaned_data.get("new_category")
            if new_category:
                category, _ = Category.objects.get_or_create(title=new_category)
                product.category = category

            # Handle new SubCategory
            new_subcategory = form.cleaned_data.get("new_subcategory")
            if new_subcategory:
                # Use the selected or newly created category
                category = product.category or form.cleaned_data.get("category")
                subcategory, _ = SubCategory.objects.get_or_create(
                    title=new_subcategory,
                    category=category
                )
                product.subcategory = subcategory

            # Handle new Brand
            new_brand = form.cleaned_data.get("new_brand")
            if new_brand:
                brand, _ = Brand.objects.get_or_create(title=new_brand)
                product.brand = brand

            # Calculate discounted price
            product.price = product.mark_price - (product.mark_price * product.discount_percent / 100)

            # Assign seller
            product.seller = request.user

            product.save()
            return redirect('seller')  # Replace with your success URL
    else:
        form = ProductForm()

    return render(request, 'main/add_product.html', {'form': form})

def sellerproduct(request):
    query = request.GET.get('search', '')
    all_products = Product.objects.filter(seller=request.user,is_deleted=False)  # Filter by logged-in user

    if query:
        all_products = all_products.filter(name__icontains=query)

    paginator = Paginator(all_products, 6)  # 6 products per page
    page_number = request.GET.get('page')
    page_products = paginator.get_page(page_number)

    context = {
        'products': page_products,
        'total_products': all_products.count(),
        'total_orders': request.user.orders.count() if hasattr(request.user, 'orders') else 0,
        'low_stock_count': all_products.filter(availability__lt=20).count(),
        'orders': request.user.orders.all() if hasattr(request.user, 'orders') else [],  # adjust as per model
    }
    return render(request,'main/sellerproduct.html',context)



from django.db.models import Avg, Count, Prefetch
from django.shortcuts import render
from .models import Order  # adjust if located elsewhere
from main.models import Rating  # adjust import if your Rating model lives elsewhere
@login_required
def sellerorders(request):
    seller = request.user

    # Orders that include any product sold by this seller
    orders = (
        Order.objects
        .filter(order_items__product__seller=seller)
        .distinct()
        .prefetch_related(
            Prefetch("order_items__product"),
            "order_items",
            "user",  # so order.user.username is available without extra query
        )
        .order_by("-date")
    )

    # Aggregate ratings for all of this seller's products
    rating_aggregates = (
        Rating.objects
        .filter(product__seller=seller)
        .values("product_id")
        .annotate(avg_rating=Avg("rating"), rating_count=Count("id"))
    )
    product_ratings_map = {
        item["product_id"]: {
            "avg": item["avg_rating"] or 0,
            "count": item["rating_count"],
        }
        for item in rating_aggregates
    }

    context = {
        "orders": orders,
        "product_ratings_map": product_ratings_map,
        "star_range": range(1, 6),  # for rendering up to 5 stars
    }
    return render(request, "main/sellerorders.html", context)





@login_required
def editproduct(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('sellerproduct')
    else:
        form = ProductForm(instance=product)

    return render(request, 'main/editproduct.html', {'form': form, 'product': product})


@login_required
def deleteproduct(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user,is_deleted=False)
    product.is_deleted = True  # Soft delete
    product.save()
    return redirect('sellerproduct')
from django.db.models import Q

@login_required
def trending_deals(request):
    # Get Ratings with rating=5
    five_star_ratings = Rating.objects.filter(rating=5)

    # Get the distinct products from those ratings
    trending_products = Product.objects.filter(id__in=five_star_ratings.values_list('product_id', flat=True).distinct())

    context = {
        "trending_products": trending_products,
    }
    return render(request, "trending_deals.html", context)
def about(request):
    return render(request,'main/about.html')
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import OrderItem

@login_required
def seller_orderitem_delete(request, item_id):
    if request.method == 'POST':
        item = get_object_or_404(OrderItem, id=item_id)
        if item.product.seller == request.user:
            item.delete()
            return redirect('sellerorders')  # replace with your orders page URL name
        else:
            return HttpResponseForbidden("You are not allowed to delete this item.")
    return redirect('sellerorders')


from django.db.models import Sum, F, FloatField
from django.db.models.functions import TruncDate
from django.shortcuts import render
from main.models import Product, Order, OrderItem
from accounts.models import SellerProfile
from khalti.models import Transaction

def admin_dashboard(request):
    # Total counts
    total_products = Product.objects.count()
    total_orders = Order.objects.count()  # number of orders
    total_sellers = SellerProfile.objects.count()

    # Total transaction amount
    total_transaction_amount = Transaction.objects.aggregate(
        total=Sum(F('amount'), output_field=FloatField())
    )['total'] or 0

    # Products data for chart
    product_names = list(Product.objects.values_list('name', flat=True))
    product_counts = list(Product.objects.values_list('stock', flat=True))

    # Orders per day (sum of quantities)
    orders_per_day = (
        OrderItem.objects
        .annotate(day=TruncDate('order__date'))
        .values('day')
        .annotate(total_qty=Sum('quantity'))
        .order_by('day')
    )

    order_dates = [o['day'].strftime('%Y-%m-%d') for o in orders_per_day]
    order_counts = [o['total_qty'] for o in orders_per_day]

    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_sellers': total_sellers,
        'total_transaction_amount': total_transaction_amount,
        'product_names': product_names,
        'product_counts': product_counts,
        'order_dates': order_dates,
        'order_counts': order_counts,
    }

    return render(request, 'admin/dashboard.html', context)


from django.shortcuts import render
from accounts.models import SellerProfile

def seller_list(request):
    # Count total sellers
    total_sellers = SellerProfile.objects.count()
    
    # Get all seller details
    sellers = SellerProfile.objects.all()
    
    context = {
        'total_sellers': total_sellers,
        'sellers': sellers
    }
    return render(request, 'admin/seller_list.html', context)
from django.shortcuts import render
from .models import Order

def order(request):
    orders = Order.objects.select_related('user').order_by('-date')
    context = {
        'orders': orders,
    }
    return render(request, 'admin/order.html', context)
