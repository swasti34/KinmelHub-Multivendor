from django.db import models
from django.conf import settings
from ckeditor.fields import RichTextField
from django.utils import timezone

class OfferProduct(models.Model):
    title=models.CharField(max_length=50)
    desc=models.TextField()
    price=models.DecimalField(max_digits=8,decimal_places=2)
    image=models.ImageField(upload_to="Offer_products")

class Category(models.Model):
    title=models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.title

class Brand(models.Model):
    title=models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.title
    
class SubCategory(models.Model):
    title=models.CharField(max_length=100, unique=True)
    category=models.ForeignKey(Category, on_delete=models.CASCADE)

    def __str__(self):
        return self.title

class Product(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, null=True)
    image = models.ImageField(upload_to="product_images")
    image2 = models.ImageField(upload_to="product_images")
    image3 = models.ImageField(upload_to="product_images")
    cart_count = models.IntegerField(default=0,null=True)
    
    desc = RichTextField(blank=True)
    mark_price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=4, decimal_places=2)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    date = models.DateTimeField(auto_now=True)
    total_quantity = models.IntegerField(null=True)
    availability = models.IntegerField(null=True)
    purchase_count = models.PositiveIntegerField(default=0)
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,null=True)  # Optional
    sold_count = models.IntegerField(default=0)
    is_deleted = models.BooleanField(default=False,null=True)
    created_at = models.DateTimeField(default=timezone.now) 
        # ➕ Add these two fields:
    seller_address = models.CharField(max_length=255, blank=True, null=True)


    def save(self, *args, **kwargs):
        mark_price = self.mark_price or 0
        discount_percent = self.discount_percent or 0
        self.price = mark_price - (mark_price * discount_percent / 100)

        if self.pk is None and self.total_quantity is None:
            self.total_quantity = self.availability

        super().save(*args, **kwargs)

    @property
    def sold(self):
        if self.total_quantity:
            return self.total_quantity - self.availability
        return 0


class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=100)
    address = models.CharField(max_length=100)
    ispay = models.BooleanField(default=False)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

# models.py
# models.py
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Rating(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "product", "order"],
                name="unique_user_product_order_rating",
            )
        ]

    def __str__(self):
        return f"{self.user} rated {self.product} ({self.order}) = {self.rating}"
