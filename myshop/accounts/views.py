from django.shortcuts import render,redirect
from django.views import View
from django.contrib import messages
from main.models import Order,Product
from .models import *



from .forms import ProfileForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import render, redirect, get_object_or_404
# Create your views here.

class Register(View):

    def get(self,request):
        return render(request,'auth/register.html')
    

    def post(self,request):
        data = request.POST
        firstname = data.get('firstname')
        lastname = data.get('lastname')
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        password1 = data.get('password1')
        phone = data.get('phone')
        address = data.get('address')

        if password == password1:
            try:
                if CustomUser.objects.filter(username=username).exists():
                    messages.error(request,'user name already exists!')
                    return redirect('register')
                if CustomUser.objects.filter(email=email).exists():
                    messages.error(request,'email already exists!')
                    return redirect('register')
                CustomUser.objects.create_user(first_name=firstname,last_name=lastname,email=email,username=username,password=password,phone=phone,address=address)
                messages.success(request,'register successfully!')
                return redirect('register')
            except Exception as e:
                messages.error(request,f'{str(e)}')
                return redirect('register')

        else:
            messages.error(request,'password and confirm password didn\'t match')
            return redirect('register')
        


from .models import CustomUser  # Make sure CustomUser is imported

from django.views import View
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login
from .models import CustomUser  # adjust import if it's elsewhere

class Log_in(View):
    def get(self, request):
        if request.user.is_authenticated:
            if request.user.is_staff or request.user.is_superuser:
                return redirect('adminbase')  # or 'admin:index' for default admin
            return redirect('index')
        return render(request, 'auth/log_in.html')

    def post(self, request):
        data = request.POST
        username = data.get('username', '').strip()
        password = data.get('password', '')

        try:
            if not CustomUser.objects.filter(username=username).exists():
                messages.error(request, 'Username does not exist!')
                return redirect('log_in')

            user = authenticate(request, username=username, password=password)
            if user is not None:
                if not user.is_active:
                    messages.error(request, 'This account is disabled.')
                    return redirect('log_in')
                login(request, user)
                messages.success(request, f"Welcome to KinmelHub, {user.first_name or user.username}!")
                if user.is_staff or user.is_superuser:
                    return redirect('adminbase')  # or use: return redirect('admin:index')
                return redirect('index')
            else:
                messages.error(request, 'Password is invalid!')
                return redirect('log_in')

        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return redirect('log_in')

                             
def log_out(request) :
    logout(request)    
    return redirect('log_in')    

@login_required(login_url='log_in')
def profile(request):
    return render(request,'profile/profile.html')           

@login_required(login_url='log_in')
def update_profile(request):
    profile,created=ProfileData.objects.get_or_create(user=request.user)
    form=ProfileForm(instance=profile)
    if request.method=='POST':
        form=ProfileForm(request.POST,request.FILES,instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    context={
        'form':form,
        'user':request.user,
        'profile':request.user.profile
    }
    return render(request,'profile/update_profile.html',context)

from main.models import Order,OrderItem, Product
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
 # adjust if in different module
from main.models import Rating, Product  # adjust imports as needed
from accounts.models import CustomUser  # or wherever your user model lives

@login_required
def myorder(request):
    # Handle POST if you're still creating orders here (seems like checkout logic)
    if request.method == 'POST':
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        cart = request.session.get('cart', {})
        uid = request.session.get('_auth_user_id')
        user = CustomUser.objects.get(id=uid)

        if not cart:
            return redirect('cart')

        order_total = sum(int(item['quantity']) * float(item['price']) for item in cart.values())

        order = Order.objects.create(
            user=user,
            phone=phone,
            address=address,
            total=order_total,
            ispay=False
        )

        for product_id, item in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                quantity = int(item.get('quantity', 0))
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity
                )
            except Product.DoesNotExist:
                continue

        request.session['cart'] = {}
        return redirect('myorder')  # ensure this name matches your URL name

    # GET: show orders with attached ratings
    uid = request.session.get('_auth_user_id')
    user = CustomUser.objects.get(id=uid)
    myorders = Order.objects.filter(user=user).order_by('-date').prefetch_related("order_items__product")

    # Collect all relevant ratings for these orders
    ratings_qs = Rating.objects.filter(user=user, order__in=myorders)
    rating_map = {
        f"{r.order.id}_{r.product.id}": r
        for r in ratings_qs
    }

    # Attach rating to each order_item for easy template access
    for order in myorders:
        for item in order.order_items.all():
            key = f"{order.id}_{item.product.id}"
            item.rating = rating_map.get(key)  # None if not rated

    context = {
        'myorder': myorders,
        'star_range': range(1, 6),
        'star_range_desc': range(5, 0, -1),
    }
    return render(request, 'profile/myorder.html', context)

    

@login_required(login_url='log_in')
def change_password(request):
    form=PasswordChangeForm(user=request.user,data=request.POST)

    if form.is_valid():
        form.save()
        return redirect("log_in")
    return render(request,"auth/change_password.html",{'form':form})
from django.http import JsonResponse

def get_product_availability(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    total = product.total_quantity
    avail = product.availability
    sold_percent = 0
    if total > 0:
        sold = total - avail
        sold_percent = int((sold * 100) / total)
    return JsonResponse({
        'sold_percent': sold_percent,
        'sold': sold,
        'total': total
    })
from .models import SellerProfile

def sellerregister(request):
    if request.method == 'POST':
        fname = request.POST['firstname']
        lname = request.POST['lastname']
        username = request.POST['username']
        email = request.POST['email']
        phone = request.POST['phone']
        address = request.POST['address']
        password = request.POST['password']
        password1 = request.POST['password1']
        shopname = request.POST['shopname']

        if password != password1:
            messages.error(request, "Passwords do not match.")
            return redirect('sellerregister')

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('sellerregister')

        user = CustomUser.objects.create_user(
            first_name=fname,
            last_name=lname,
            username=username,
            email=email,
            password=password
        )
        user.save()

        # Create SellerProfile
        SellerProfile.objects.create(
            user=user,
            shopname=shopname,
            phone=phone,
            address=address
        )

        messages.success(request, "Seller account created successfully. Please log in.")
        return redirect('sellerlogin')

    return render(request, 'auth/sellerregister.html')

from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CustomUser  # Make sure this is your custom user model

def sellerlogin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Check if user exists first (optional but helpful for clearer error messages)
        if not CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username does not exist.")
            return redirect('sellerlogin')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Confirm the user is a seller (has SellerProfile)
            if hasattr(user, 'sellerprofile'):
                login(request, user)
                return redirect('seller')  # Your seller dashboard/view
            else:
                messages.error(request, "You are not registered as a seller.")
                return redirect('sellerlogin')
        else:
            messages.error(request, "Invalid password.")
            return redirect('sellerlogin')

    return render(request, 'auth/sellerlogin.html')









from django.contrib import messages
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required

@login_required
@require_POST
def submit_rating(request, order_id, product_id):
    uid = request.session.get('_auth_user_id')
    user = CustomUser.objects.get(id=uid)

    order = get_object_or_404(Order, id=order_id, user=user)
    if not order.ispay:
        messages.error(request, "You must complete payment before rating.")
        return redirect('myorder')

    # Find the corresponding order item
    try:
        order_item = order.order_items.get(product_id=product_id)
    except OrderItem.DoesNotExist:
        messages.error(request, "Invalid product for this order.")
        return redirect('myorder')

    # Count existing ratings for this order-product
    existing_count = Rating.objects.filter(order=order, product_id=product_id, user=user).count()
    if existing_count >= order_item.quantity:
        messages.info(request, "You have already submitted all possible ratings for this item.")
        return redirect('myorder')

    # Validate rating value
    rating_value = request.POST.get("rating")
    try:
        rating_value = int(rating_value)
    except (TypeError, ValueError):
        messages.error(request, "Invalid rating value.")
        return redirect('myorder')

    if rating_value < 1 or rating_value > 5:
        messages.error(request, "Rating must be between 1 and 5.")
        return redirect('myorder')

    # Create new rating (no uniqueness constraint)
    Rating.objects.create(
        order=order,
        product_id=product_id,
        user=user,
        rating=rating_value
    )
    messages.success(request, "Thank you for your rating!")
    return redirect('myorder')


@login_required
def my_orders_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("order_items__product")
    
    ratings = Rating.objects.filter(order__in=orders, user=request.user)
    
    rating_map = {}
    for r in ratings:
        key = f"{r.order.id}_{r.product.id}"
        rating_map[key] = r
    
    context = {
        "myorder": orders,
        "rating_map": rating_map,
    }
    return render(request, "profile/myorder.html", context)
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Prefetch

from main.models import Order, OrderItem  # adjust imports to your actual names

@login_required
def order_list_view(request):
    # Admins see all orders; regular users see only their own
    if request.user.is_staff or request.user.is_superuser:
        orders = (
            Order.objects.all()
            .select_related('user')  # customer
            .prefetch_related(
                Prefetch(
                    'order_items',
                    queryset=OrderItem.objects.select_related('product__seller', 'rating')
                )
            )
            .order_by('-created_at')  # assuming you have a timestamp
        )
    else:
        orders = (
            Order.objects.filter(user=request.user)
            .prefetch_related(
                Prefetch(
                    'order_items',
                    queryset=OrderItem.objects.select_related('product__seller', 'rating')
                )
            )
            .order_by('-created_at')
        )

    context = {
        'myorder': orders,
        'star_range': range(1, 6),
    }
    return render(request, 'profile/adminorder.html', context)


from django.db.models import Sum
from django.db.models.functions import TruncDate

def admin_dashboard(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_sellers = SellerProfile.objects.count()

    # Products data for chart
    product_names = list(Product.objects.values_list('name', flat=True))
    product_counts = list(Product.objects.values_list('stock', flat=True))

    # Orders per day for chart
    orders_per_day = (
        Order.objects
        .annotate(day=TruncDate('date'))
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


from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import render
from main.models import Order

def order(request):
    # Get all orders
    orders = Order.objects.select_related('user').order_by('-date')

    # Aggregate orders per day
    orders_by_date = (
        Order.objects
        .annotate(date_only=TruncDate('date'))
        .values('date_only')
        .annotate(order_count=Count('id'))
        .order_by('date_only')
    )

    order_dates = [str(o['date_only']) for o in orders_by_date]
    order_counts = [o['order_count'] for o in orders_by_date]

    context = {
        'orders': orders,
        'order_dates': order_dates,
        'order_counts': order_counts,
    }

    return render(request, 'admin/order.html', context)

from django.shortcuts import render
from main.models import Product

def adminproduct(request):
    products = Product.objects.all()

    # For chart
    top_products = Product.objects.order_by('-purchase_count')[:10]  # top 10 products
    product_names = [p.name for p in top_products]
    product_counts = [p.purchase_count for p in top_products]

    context = {
        'products': products,
        'product_names': product_names,
        'product_counts': product_counts,
    }
    return render(request, 'admin/adminproduct.html', context)


from django.shortcuts import render, get_object_or_404, redirect
from main.models import Product


def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()  # Or use soft delete if needed
    return redirect('adminproduct')
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from main.models import Order  # Adjust import

def delete_order(request, id):
    order = get_object_or_404(Order, id=id)
    order.delete()
    messages.success(request, "Order deleted successfully!")
    return redirect('order')  # Replace with your admin orders page

