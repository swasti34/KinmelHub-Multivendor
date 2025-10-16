from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView
 
urlpatterns = [
            path('register/',Register.as_view(),name='register'),
            path('login/',Log_in.as_view(),name='log_in'),
            path('logout/',log_out,name="log_out"),
            path('profile/',profile,name='profile'),
            path('update_profile',update_profile,name="update_profile"),
            path('myorder/',myorder,name="myorder"),
            path('sellerregister/',sellerregister,name="sellerregister"),
            path('sellerlogin/',sellerlogin,name="sellerlogin"),
            
            path("change_password/",change_password,name="change_password"),
        path('password_reset/', auth_views.PasswordResetView.as_view(template_name='auth/password_reset.html'), name='password_reset'),
        path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(template_name='auth/password_reset_done.html'), name='password_reset_done'),
        path('password_reset_confirm/<uidb64>/<token>/',auth_views.PasswordResetConfirmView.as_view(template_name='auth/password_reset_confirm.html'), name='password_reset_confirm'),
        path('password_reset_complete/', auth_views.PasswordResetCompleteView.as_view(template_name='auth/password_reset_complete.html'), name='password_reset_complete'),
    
    # correct if included via path('account/', include(...))
    path('order/<int:order_id>/', my_orders_view, name='order_detail'),
    path('submit-rating/<int:order_id>/<int:product_id>/', submit_rating, name='submit_rating'),
    path('admin/dashboard/', admin_dashboard, name='admin_dashboard'),
        path('sellers/', seller_list, name='seller_list'),
    path('adminproduct/', adminproduct, name='adminproduct'),
        path('order/', order, name='order'),
        path('delete-order/<int:id>/', delete_order, name='delete_order'),

        
        path('deleteproduct/<int:id>/', delete_product, name='delete_product'),
    



        
]
