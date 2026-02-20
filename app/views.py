from django.shortcuts import render, redirect
from app.models import CourseModel, StaffModel, StudentModel
from django.contrib.auth.models import User, auth
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.db import IntegrityError


# ---------------- HOME PAGES ---------------- #

def Home_page(request):
    return render(request, "home_page.html")


def contact_page(request):
    return render(request, "contact.html")


def Register_page(request):
    try:
        course = CourseModel.objects.all()
        return render(request, "signup_page.html", {'course': course})
    except Exception:
        messages.error(request, "Unable to load registration page.")
        return redirect("Home_page")


def add_course_page(request):
    return render(request, "add_course.html")


def admin_home(request):
    return render(request, "admin_home.html")


def staff_home(request):
    return render(request, "staff_home.html")


# ---------------- ADD COURSE ---------------- #

def add_course(request):
    if request.method == "POST":
        try:
            crs_name = request.POST.get("course_name")
            crs_fee = request.POST.get("course_fee")

            if not crs_name or not crs_fee:
                messages.error(request, "All fields are required.")
                return redirect("add_course_page")

            CourseModel.objects.create(
                course_name=crs_name,
                course_fee=crs_fee
            )

            messages.success(request, "Course added successfully.")
            return redirect("Show_all_course")

        except Exception:
            messages.error(request, "Error adding course.")
            return redirect("add_course_page")

    return redirect("add_course_page")


# ---------------- LOGIN ---------------- #

def login_page(request):
    return render(request, "login.html")


def login(request):
    if request.method == "POST":
        try:
            username = request.POST.get("username")
            password = request.POST.get("password")

            if not username or not password:
                messages.error(request, "All fields are required.")
                return redirect("login_page")

            user = auth.authenticate(username=username, password=password)

            if user:
                auth.login(request, user)

                if user.is_superuser:
                    return redirect("admin_home")
                else:
                    request.session['uid'] = user.id
                    return redirect("staff_home")
            else:
                messages.error(request, "Invalid username or password.")
                return redirect("login_page")

        except Exception:
            messages.error(request, "Login failed.")
            return redirect("login_page")

    return redirect("login_page")


def logout(request):
    try:
        auth.logout(request)
    except Exception:
        messages.error(request, "Logout failed.")
    return redirect("Home_page")


# ---------------- CREATE USER ---------------- #

def create_user(request):
    if request.method == "POST":
        try:
            first_name = request.POST.get("first_name")
            last_name = request.POST.get("last_name")
            username = request.POST.get("username")
            email = request.POST.get("email")
            password = request.POST.get("password")
            cpassword = request.POST.get("cpassword")

            address = request.POST.get("address")
            age = request.POST.get("age")
            phone = request.POST.get("phone")
            gender = request.POST.get("gender")
            select = request.POST.get("select")

            if not all([first_name, username, email, password, cpassword]):
                messages.error(request, "Please fill all required fields.")
                return redirect("Register_page")

            if password != cpassword:
                messages.error(request, "Passwords do not match.")
                return redirect("Register_page")

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
                return redirect("Register_page")

            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already exists.")
                return redirect("Register_page")

            # Course validation
            try:
                course = CourseModel.objects.get(id=select)
            except ObjectDoesNotExist:
                messages.error(request, "Selected course does not exist.")
                return redirect("Register_page")

            user = User.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                password=password
            )

            image = request.FILES.get("file")

            StaffModel.objects.create(
                staff_address=address,
                staff_age=age,
                staff_phone=phone,
                staff_gender=gender,
                Image=image,
                course=course,
                staff=user
            )

            # Safe email sending
            try:
                send_mail(
                    "Registration Completed",
                    f"Dear {first_name}, your account has been created.",
                    settings.EMAIL_HOST_USER,
                    [email],
                    fail_silently=True
                )
            except Exception:
                pass

            messages.success(request, "Registration successful.")
            return redirect("login_page")

        except IntegrityError:
            messages.error(request, "Database error occurred.")
        except Exception:
            messages.error(request, "Registration failed.")

    return redirect("Register_page")


# ---------------- PROFILE ---------------- #

def profile(request):
    try:
        if 'uid' not in request.session:
            return redirect('login_page')

        userId = request.session.get('uid')
        user = StaffModel.objects.get(staff=userId)

        return render(request, 'staff_profile.html', {'user': user})

    except ObjectDoesNotExist:
        messages.error(request, "Profile not found.")
        return redirect("staff_home")
    except Exception:
        messages.error(request, "Something went wrong.")
        return redirect("staff_home")


# ---------------- EDIT STAFF ---------------- #

def edit_staff(request, userId):
    try:
        user = StaffModel.objects.get(staff=userId)
        course = CourseModel.objects.all()
        return render(request, 'edit_staff.html', {'user': user, 'course': course})
    except ObjectDoesNotExist:
        messages.error(request, "Staff not found.")
        return redirect("staff_home")


# ---------------- UPDATE STAFF ---------------- #

def update_staff(request, userId):
    try:
        user = User.objects.get(id=userId)
        staff = StaffModel.objects.get(staff=userId)

        if request.method == "POST":

            user.first_name = request.POST.get("first_name")
            user.last_name = request.POST.get("last_name")
            user.username = request.POST.get("username")
            user.email = request.POST.get("email")

            staff.staff_age = request.POST.get("age")
            staff.staff_address = request.POST.get("address")
            staff.staff_gender = request.POST.get("gender")
            staff.staff_phone = request.POST.get("phone")

            # Image handling
            new = request.FILES.get("file")
            if new:
                staff.Image = new

            # Course validation
            select = request.POST.get("select")
            try:
                course = CourseModel.objects.get(id=select)
                staff.course = course
            except ObjectDoesNotExist:
                messages.error(request, "Invalid course selected.")
                return redirect("edit_staff", userId=userId)

            user.save()
            staff.save()

            messages.success(request, "Profile updated successfully.")
            return redirect("profile")

    except ObjectDoesNotExist:
        messages.error(request, "User not found.")
    except Exception:
        messages.error(request, "Error updating profile.")

    return redirect("staff_home")

    
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash

@login_required
def change_password(request):
    if request.method == "POST":
        try:
            old_password = request.POST.get("old_password")
            new_password = request.POST.get("new_password")
            confirm_new_password = request.POST.get("confirm_new_password")

            if not old_password or not new_password or not confirm_new_password:
                messages.error(request, "All fields are required.")
                return redirect("change_password")

            user = request.user

            if not user.check_password(old_password):
                messages.error(request, "Incorrect old password.")
                return redirect("change_password")

            if new_password != confirm_new_password:
                messages.error(request, "New passwords do not match.")
                return redirect("change_password")

            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request, user)

            messages.success(request, "Password changed successfully.")
            return redirect("profile")

        except Exception:
            messages.error(request, "Error changing password.")
            return redirect("change_password")

    return render(request, "change_password.html")


def add_student_page(request):
    try:
        courses = CourseModel.objects.all()
        return render(request, "add_student.html", {"courses": courses})
    except Exception:
        messages.error(request, "Unable to load page.")
        return redirect("staff_home")


def add_student(request):
    if request.method == "POST":
        try:
            sname = request.POST.get("sname")
            sage = request.POST.get("sage")
            sphone = request.POST.get("sphone")
            semail = request.POST.get("semail")
            saddress = request.POST.get("saddress")
            select = request.POST.get("select")

            if not all([sname, sage, sphone, semail, saddress, select]):
                messages.error(request, "All fields are required.")
                return redirect("add_student_page")

            try:
                course = CourseModel.objects.get(id=select)
            except ObjectDoesNotExist:
                messages.error(request, "Selected course not found.")
                return redirect("add_student_page")

            image = request.FILES.get("file")

            StudentModel.objects.create(
                student_name=sname,
                stuent_age=sage,
                student_address=saddress,
                stuent_phone=sphone,
                course=course,
                Image=image,
                student_email=semail
            )

            messages.success(request, "Student created successfully.")
            return redirect("Display_student_details")

        except IntegrityError:
            messages.error(request, "Database error occurred.")
        except Exception:
            messages.error(request, "Error creating student.")

    return redirect("add_student_page")

def staff_details(request):
    try:
        user = StaffModel.objects.all()
        return render(request, "staff_list.html", {"user": user})
    except Exception:
        messages.error(request, "Unable to fetch staff details.")
        return redirect("admin_home")

def Delete_staff(request, userId):
    try:
        user = User.objects.get(id=userId)
        user.delete()
        messages.success(request, "Staff deleted successfully.")
    except ObjectDoesNotExist:
        messages.error(request, "Staff not found.")
    except Exception:
        messages.error(request, "Error deleting staff.")

    return redirect("staff_details")

def Display_student_details(request):
    try:
        student = StudentModel.objects.all()
        return render(request, "student_details.html", {"student": student})
    except Exception:
        messages.error(request, "Unable to fetch students.")
        return redirect("staff_home")

def Edit_student_page(request, pk):
    try:
        student = StudentModel.objects.get(id=pk)
        course = CourseModel.objects.all()
        return render(request, "edit_student.html", {'student': student, "course": course})
    except ObjectDoesNotExist:
        messages.error(request, "Student not found.")
        return redirect("Display_student_details")

def Edit_student_details(request, pk):
    if request.method == "POST":
        try:
            student = StudentModel.objects.get(id=pk)

            student.student_name = request.POST.get("sname")
            student.stuent_age = request.POST.get("sage")
            student.stuent_phone = request.POST.get("sphone")
            student.student_address = request.POST.get("saddress")
            student.student_email = request.POST.get("semail")

            new = request.FILES.get("file")
            if new:
                student.Image = new

            select = request.POST.get("select")
            try:
                course = CourseModel.objects.get(id=select)
                student.course = course
            except ObjectDoesNotExist:
                messages.error(request, "Invalid course selected.")
                return redirect("Edit_student_page", pk=pk)

            student.save()
            messages.success(request, "Student updated successfully.")
            return redirect("Display_student_details")

        except ObjectDoesNotExist:
            messages.error(request, "Student not found.")
        except Exception:
            messages.error(request, "Error updating student.")

    return redirect("Display_student_details")
    
def Show_all_course(request):
    try:
        course = CourseModel.objects.all()
        return render(request, "course_page.html", {'course': course})
    except Exception:
        messages.error(request, "Unable to load courses.")
        return redirect("admin_home")

def Edit_course(request, pk):
    try:
        course = CourseModel.objects.get(id=pk)
        return render(request, "edit_course.html", {'course': course})
    except ObjectDoesNotExist:
        messages.error(request, "Course not found.")
        return redirect("Show_all_course")

def Edit_course_function(request, pk):
    try:
        course = CourseModel.objects.get(id=pk)

        if request.method == "POST":
            course.course_name = request.POST.get("cname")
            course.course_fee = request.POST.get("cfee")
            course.save()

            messages.success(request, "Course updated successfully.")
            return redirect("Show_all_course")

    except ObjectDoesNotExist:
        messages.error(request, "Course not found.")
    except Exception:
        messages.error(request, "Error updating course.")

    return redirect("Show_all_course")
    
def Delete_course(request, pk):
    try:
        delete = CourseModel.objects.get(id=pk)
        delete.delete()
        messages.success(request, "Course deleted successfully.")
    except ObjectDoesNotExist:
        messages.error(request, "Course not found.")
    except Exception:
        messages.error(request, "Error deleting course.")

    return redirect("Show_all_course")
