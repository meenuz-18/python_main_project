from django.urls import path
from .views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns=[
    path('Home/',homepage,name='home'),
    path('login/',loginpage,name='login_view'),
    path('logout/', logout_view, name='logout_view'),
    path('reg/',register,name='register'),
    path('about/',about,name='about'),
    path('admin_dashboard/',admin_dashboard,name='admin_dashboard'),
    path('profile/',profile,name='profile'),
    path('edit_profile/', edit_profile, name='edit_profile'),
    path('customer_dashboard/', customer_dashboard, name='customer_dashboard'),
    path('worker_dashboard/', worker_dashboard, name='worker_dashboard'),
    path("book_service/<int:service_id>/workers/", book_service, name="book_service"),
    path('confirm_booking/<int:worker_service_id>/', confirm_booking, name='confirm_booking'),
    path('my_bookings/', my_bookings, name='my_bookings'),
    path('add_review/<int:booking_id>/', add_review, name='add_review'),
    path('admin_service/', admin_service, name='admin_service'),
    path('edit_service/<int:pk>/', edit_service, name='edit_service'),
    path('delete_service/<int:pk>/', delete_service, name='delete_service'),
    path('edit_service_category/<int:pk>/', edit_service_category, name='edit_service_category'),
    path('delete_service_category/<int:pk>/', delete_service_category, name='delete_service_category'),
    path('add_service_category/', add_service_category, name='add_service_category'),
    path('add_service/', add_service, name='add_service'),
    path('reviews_list/', reviews_list, name='reviews_list'),
    path('user_list/', user_list, name='user_list'),
    path('worker_list/', worker_list, name='worker_list'),
    path('bookings_list/', bookings_list, name='bookings_list'),
    path('manage_booking/<int:booking_id>/<str:action>/', manage_booking, name='manage_booking'),
    path('manage_user/<int:user_id>/<str:action>/', manage_user, name='manage_user'),
    path('service_categories/', service_categories, name='service_categories'),
    path('category_services/<int:category_id>/', category_services, name='category_services'),
    path('cancel_booking/<int:booking_id>/', cancel_booking, name='cancel_booking'),
    path('payment/<int:booking_id>/', payment_page, name='payment_page'), 
    path('payment_success/<int:booking_id>/', payment_success, name='payment_success'), 
    path('payment_list/', payment_list, name='payment_list'),
    path('earnings/', worker_earnings, name='earnings'),
    path('view_review/<int:booking_id>/', view_review, name='view_review'),
    path('view_invoice/<int:booking_id>/', view_invoice, name='view_invoice'),

]
 
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


