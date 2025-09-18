from django.http import Http404
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required,user_passes_test
from django.contrib import messages
from .models import *
from django.contrib.auth.models import User
from .forms import RegisterForm,ProfileUpdateForm, ServiceCategoryForm, ServiceForm
from django.utils import timezone
from django.utils.timezone import now
from datetime import datetime

def homepage(request):
    return render(request, 'home.html')

def loginpage(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            try:
                profile = Profile.objects.get(user=user)
                if user.is_superuser:
                    return redirect("admin_dashboard")
                elif profile.user_type == "worker":
                    return redirect("worker_dashboard")
                elif profile.user_type == "customer":
                    return redirect("customer_dashboard")
            except Profile.DoesNotExist:
                messages.error(request, "Profile not found for this user.")
                return redirect("login")

        else:
            messages.error(request, "Invalid username or password")
            return redirect("login_view")

    return render(request, "login.html")

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
                password=form.cleaned_data["password1"]
            )
            Profile.objects.create(
                user=user,
                user_type=form.cleaned_data["user_type"]
            )
            login(request, user)
            return redirect("customer_dashboard" if form.cleaned_data["user_type"] == "customer" else "worker_dashboard")
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect('login_view')


def about(request):
    return render(request,'about.html')

def is_admin(user):
    return hasattr(user, "profile") and user.profile.user_type == "admin"


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_users = User.objects.filter(profile__user_type="customer").count()
    total_workers = User.objects.filter(profile__user_type="worker").count()
    all_bookings = Booking.objects.all().count()
    total_reviews = Review.objects.count()

    context = {
        "total_users": total_users,
        "total_workers": total_workers,
        "all_bookings": all_bookings,
        "total_reviews": total_reviews,
    }
    return render(request, "admin_dash.html", context)


@login_required
@user_passes_test(is_admin)
def admin_service(request):
    categories = ServiceCategory.objects.all()
    services = Service.objects.all()
    return render(request, "admin_service.html", {"categories": categories, "services": services})

def add_service_category(request):
    if request.method == "POST":
        form = ServiceCategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("admin_service")
    else:
        form = ServiceCategoryForm()
    return render(request, "add_service_category.html", {"form": form})

def edit_service_category(request, pk):
    category = get_object_or_404(ServiceCategory, pk=pk)
    if request.method == "POST":
        form = ServiceCategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            return redirect("admin_service")
    else:
        form = ServiceCategoryForm(instance=category)
    return render(request, "edit_service.html", {"form": form, "title": "Edit Service Category"})

def delete_service_category(request, pk):
    category = get_object_or_404(ServiceCategory, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("admin_service")
    return render(request, "confirm_delete.html", {"object": category, "type": "Category"})


def add_service(request):
    if request.method == "POST":
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("admin_service")
    else:
        form = ServiceForm()
    return render(request, "add_service.html", {"form": form})

def edit_service(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == "POST":
        form = ServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            return redirect("admin_service")
    else:
        form = ServiceForm(instance=service)
    return render(request, "edit_service.html", {"form": form, "title": "Edit Service"})

def delete_service(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == "POST":
        service.delete()
        return redirect("admin_service")
    return render(request, "confirm_delete.html", {"object": service, "type": "Service"})


@login_required
@user_passes_test(is_admin)
def user_list(request):
    customers = Profile.objects.filter(user_type="customer")
    return render(request, "user_list.html", {"customers": customers})


@login_required
@user_passes_test(is_admin)
def worker_list(request):
    workers = Profile.objects.filter(user_type="worker")
    return render(request, "worker_list.html", {"workers": workers})


@login_required
@user_passes_test(is_admin)
def reviews_list(request):
    reviews = Review.objects.all()
    return render(request, "reviews_list.html", {"reviews": reviews})

@login_required
@user_passes_test(is_admin)
def bookings_list(request):
    bookings = (
        Booking.objects
        .select_related("customer", "worker_service")
        .order_by("-booking_date")
    )
    return render(request, "bookings_list.html", {"bookings": bookings})

@login_required
@user_passes_test(is_admin)
def manage_user(request, user_id, action):
    user = get_object_or_404(User, id=user_id)

    if action == "approve":
        user.is_active = True
    elif action == "block":
        user.is_active = False

    user.save()
    return redirect(request.META.get("HTTP_REFERER", "user_list"))

@login_required
@user_passes_test(is_admin)
def payment_list(request):
    payments = Payment.objects.select_related(
        "booking__customer__user",
        "booking__worker_service__worker__user"
    )
    return render(request, "payment_list.html", {"payments": payments})


@login_required
def manage_booking(request, booking_id, action):
    booking = get_object_or_404(Booking, id=booking_id)
    user_type = request.user.profile.user_type

    # Restrict access: only worker or admin can use manage_booking
    if user_type not in ["worker", "admin"]:
        messages.error(request, "You do not have permission to update bookings.")
        return redirect("my_bookings")

    # Admin can manage all bookings
    if user_type == "admin":
        allowed_status = ["pending", "accepted", "in_progress", "completed", "cancelled"]

    else:  # Worker
        # Ensure worker is assigned to this booking
        if booking.worker_service.worker != request.user.profile:
            messages.error(request, "You can only manage your own bookings.")
            return redirect("my_bookings")
        allowed_status = ["pending", "accepted", "in_progress", "completed", "cancelled"]

    # Handle actions
    if action == "accept" and booking.status == "pending":
        booking.status = "accepted"
    elif action == "in_progress" and booking.status == "accepted":
        booking.status = "in_progress"
    elif action == "completed" and booking.status in ["accepted", "in_progress"]:
        booking.status = "completed"
    elif action == "cancel" and booking.status in ["pending", "accepted", "in_progress"]:
        booking.status = "cancelled"
    else:
        if user_type == "admin":
            return redirect("bookings_list")
        return redirect("my_bookings")

    booking.save()
    messages.success(request, f"Booking status updated to {booking.status.capitalize()}")

    # Redirect based on user
    # if user_type == "admin":
    #     return redirect("bookings_list")
    return redirect("my_bookings")


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    user_type = request.user.profile.user_type

    # Customer can cancel only their own booking
    if user_type == "customer":
        if booking.customer != request.user.profile:
            messages.error(request, "You are not allowed to cancel this booking.")
            return redirect("my_bookings")

    # Worker can cancel only their own assigned booking
    elif user_type == "worker":
        if booking.worker_service.worker != request.user.profile:
            messages.error(request, "You are not allowed to cancel this booking.")
            return redirect("my_bookings")

    # Cancel allowed only if still active
    if booking.status in ["pending", "accepted"]:
        booking.status = "cancelled"
        booking.save()
        messages.success(request, "Booking cancelled successfully.")
    else:
        messages.error(request, "This booking cannot be cancelled.")

    return redirect("my_bookings")


@login_required
def profile(request):
    pro = Profile.objects.get(user=request.user)
    return render(request,'profile.html',{'pro':pro})

@login_required
def edit_profile(request):
    profile = request.user.profile
    service_categories = ServiceCategory.objects.all()
    services = None

    # Get worker service details if worker
    worker_service = None
    if profile.user_type == "worker":
        worker_service = WorkerService.objects.filter(worker=profile).first()
    if worker_service and worker_service.service_category:
        services = Service.objects.filter(category=worker_service.service_category)

    else:
        services = Service.objects.all()
    
    service_categories = ServiceCategory.objects.all()
    if request.method == "POST":
        # update basic profile fields
        request.user.first_name = request.POST.get("first_name")
        request.user.last_name = request.POST.get("last_name")
        request.user.email = request.POST.get("email")
        request.user.save()

        profile.phone = request.POST.get("phone")
        profile.address = request.POST.get("address")
        if "profile_picture" in request.FILES:
            profile.profile_picture = request.FILES["profile_picture"]
        profile.save()

        if profile.user_type == "worker":
            # Save worker-specific details
            category_id = request.POST.get("service_category")
            selected_services = request.POST.getlist("services")
            experience = request.POST.get("experience")
            price = request.POST.get("price")

            if worker_service is None:
                worker_service = WorkerService.objects.create(
                    worker=profile,
                    service_category_id=category_id,
                    price=price,  # set default, can be updated later
                    experience=experience
                )
            else:
                worker_service.service_category_id = category_id
                worker_service.experience = experience
                worker_service.price = price
                worker_service.save()

            worker_service.services.set(selected_services)  # many-to-many

        return redirect("edit_profile")

    return render(request, "edit_profile.html", {
        "service_categories": service_categories,
        "services": services,
        "worker_service": worker_service,
    })

def customer_dashboard(request):
    return render(request,'cust_dash.html')

def worker_dashboard(request):
    return render(request,'worker_dash.html')

def book_service(request, service_id):

    service = get_object_or_404(Service, id=service_id)

    worker_services = WorkerService.objects.filter(services=service, availability=True)

    return render(request, "book_service.html", {
        "services": service,
        "worker_services": worker_services
    })

@login_required
def confirm_booking(request, worker_service_id):
    worker_service = get_object_or_404(WorkerService, id=worker_service_id)
    today = now() 

    if request.method == "POST":
        scheduled_date = request.POST.get("scheduled_date")
        address = request.POST.get("address")
    

        if scheduled_date < str(today):
            messages.error(request, "You cannot select a past date.")
            return redirect("confirm_booking", worker_service_id=worker_service.id)
        total_price = worker_service.price + sum(s.base_price for s in worker_service.services.all())

        booking = Booking.objects.create(
            customer=request.user.profile,
            worker_service=worker_service,
            scheduled_date=scheduled_date,
            address=address,
            total_price=total_price
        )
        booking.save()
        return redirect("payment_page", booking_id=booking.id)

    return render(request, "confirm_booking.html", {
        "worker_service": worker_service,
        "today": now(),
    })

@login_required
def my_bookings(request):
    if request.user.profile.user_type == "customer":
        bookings = Booking.objects.filter(customer=request.user.profile)
    else:
        bookings = Booking.objects.filter(worker_service__worker=request.user.profile)

    return render(request, "my_bookings.html", {"bookings": bookings})

@login_required
def add_review(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user.profile)

    if request.method == "POST":
        rating = request.POST.get("rating")
        comment = request.POST.get("comment")

        # Use update_or_create to avoid IntegrityError
        review, created = Review.objects.update_or_create(
            booking=booking,
            defaults={"rating": rating, "comment": comment}
        )

        if created:
            messages.success(request, "Your review has been added ✅")
        else:
            messages.success(request, "Your review has been updated ✏️")

        return redirect("my_bookings")

    return render(request, "add_review.html", {"booking": booking})


def view_review(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    review = get_object_or_404(Review, booking=booking)

    return render(request, "view_review.html", {
        "booking": booking,
        "review": review
    })

# Show all service categories
def service_categories(request):
    categories = ServiceCategory.objects.all()
    return render(request, "service.html", {"categories": categories})


def category_services(request, category_id):
    category = get_object_or_404(ServiceCategory, id=category_id)
    services = category.services.all()  
    profile = None
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
        except Profile.DoesNotExist:
            pass
    return render(request, "service_categories.html", {"category": category, "services": services,"profile":profile})



def payment_page(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if request.method == "POST":
        method = request.POST.get("payment_method")

        # Dummy payment success
        payment, created = Payment.objects.get_or_create(
            booking=booking,
            defaults={
                "amount": booking.total_price,
                "status": "paid"
            }
        )
        if not created:
            payment.amount = booking.total_price
            payment.status = "paid"
            payment.save()

        booking.status = "pending"
        booking.save()

        return redirect("payment_success", booking_id=booking.id)

    return render(request, "payment.html", {"booking": booking})


def payment_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, "payment_success.html", {"booking": booking})


@login_required
def worker_earnings(request):

    # Get all payments for completed jobs of this worker
    bookings = Booking.objects.filter(
        worker_service__worker=request.user.profile,
        status='completed'
    )
    payments = Payment.objects.filter(booking__in=bookings, status='paid')

    total_earnings = sum(p.amount for p in payments)

    context = {
        "payments": payments,
        "total_earnings": total_earnings
    }
    return render(request, "earnings.html", context)


def view_invoice(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, "view_invoice.html", {"booking": booking})