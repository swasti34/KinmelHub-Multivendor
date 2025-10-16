from django.urls import path
from .views import *


urlpatterns = [
    path('',index,name="index"),
    path('product_details/<int:id>',product_details,name='product_details'),
    #cart session
path('cart/add/<int:product_id>/', cart_add, name='cart-add'),
    path('cart/item_clear/<int:id>/', item_clear, name='item_clear'),
    path('cart/item_increment/<int:id>/',item_increment, name='item_increment'),
    path('cart/item_decrement/<int:id>/',item_decrement, name='item_decrement'),
    path('cart/cart_clear/', cart_clear, name='cart_clear'), 
    path('cart/cart-detail/',cart_detail,name='cart_detail'),
    path('seller/orderitem/delete/<int:item_id>/', seller_orderitem_delete, name='seller_orderitem_delete'),

    path('contact/',contact,name="contact"),
    path('blog/',blog,name="blog"),
    path('add-product/', add_product, name='add_product'),
    path('all-products/', allproduct, name='allproduct'),
    path('seller/',seller,name="seller"),
    path('sellerproduct/',sellerproduct,name="sellerproduct"),
    path('sellerorders/',sellerorders,name="sellerorders"),
    path('editproduct<int:pk>/', editproduct, name='editproduct'),
    path('deleteproduct<int:pk>/', deleteproduct, name='deleteproduct'),
    path('about/',about,name='about'),

   
    





    


]
