from django.db import models
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import IssueReport, Student, Result, Subject
from .forms import ResultUploadForm
from .utils import process_result_sheet, generate_marksheet
import pandas as pd


# Signup View
def signup(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
        else:
            user = User.objects.create_user(username=name, email=email, password=password)
            user.save()
            messages.success(request, "Account created successfully. Please log in.")
            return redirect("signin")

    return render(request, "signup.html")


# Signin View
def signin(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = User.objects.filter(email=email).first()
        if user:
            user = authenticate(request, username=user.username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, "Login successful!")
                return redirect("home")
            else:
                messages.error(request, "Invalid email or password.")
        else:
            messages.error(request, "User does not exist.")

    return render(request, "signin.html")  # Fixed wrong template


# Signout View
def signout(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("signin")


# Home Page (After Login)
def home(request):
    students = Student.objects.prefetch_related("result_set").all()  # Fixed incorrect prefetching
    return render(request, "home.html", {"students": students})


# Issue Report View
def report_view(request):
    if request.method == "POST":
        student_name = request.POST.get("student_name")
        register_number = request.POST.get("register_number")
        issue_description = request.POST.get("issue_description")

        IssueReport.objects.create(
            student_name=student_name,
            register_number=register_number,
            issue_description=issue_description
        )

        messages.success(request, "Your report has been submitted successfully!")
        return redirect("report_view")

    return render(request, "report_issue.html")


# Result Summary View
def result_summary(request):
    total_students = Student.objects.count()
    failed_students = Result.objects.filter(grade='F').count()
    pass_percentage = (total_students - failed_students) / total_students * 100 if total_students else 0
    results = Result.objects.all()

    summary = {
        "total_students": total_students,
        "failed_students": failed_students,
        "pass_percentage": pass_percentage
    }

    return render(request, "result_summary.html", {"summary": summary, "results": results})


# Student Details View
def student_details(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    student_results = Result.objects.filter(student=student)

    return render(request, "student_details.html", {
        "student": student,
        "student_results": student_results
    })


# Download Marksheet View
def download_marksheet(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    marksheet = generate_marksheet(student)
    return marksheet  # Return as file response


# Upload Results View
def upload_results(request):
    # if request.method == "POST":
    #     form = ResultUploadForm(request.POST, request.FILES)

    #     file = request.FILES.get("file")  # Use .get() to avoid KeyError
    #     if not file:
    #         messages.error(request, "No file uploaded! Please select a file.")
    #         return render(request, "upload_results.html", {"form": form})

    #     try:
    #         df = pd.read_excel(file)  # Read the uploaded Excel file

    #         for _, row in df.iterrows():
    #             student, _ = Student.objects.get_or_create(
    #                 register_number=row.get("Register Number", ""),
    #                 defaults={"name": row.get("Student Name", "")}
    #             )

    #             subject_name = row.get("Subject", "").strip()
    #             subject, _ = Subject.objects.get_or_create(subject_name=subject_name)

    #             Result.objects.create(
    #                 student=student,
    #                 semester=row.get("Semester", 1),
    #                 subject=subject,
    #                 grade=row.get("Grade", ""),
    #                 earned_credits=row.get("Earned Credits", 0)
    #             )

    #         messages.success(request, "✅ File uploaded successfully!")
    #         return redirect("upload_results")

    #     except Exception as e:
    #         messages.error(request, f"Error processing file: {e}")

    # else:
    #     form = ResultUploadForm()

    # return render(request, "upload_results.html", {"form": form})
    if request.method == "POST":
        form = ResultUploadForm(request.POST, request.FILES)

        file = request.FILES.get("file")  # Use .get() to avoid KeyError
        if not file:
            messages.error(request, "No file uploaded! Please select a file.")
            return render(request, "upload_results.html", {"form": form})

        try:
            # Detect file extension
            file_ext = file.name.split('.')[-1]

            if file_ext == "xlsx":
                df = pd.read_excel(file, engine="openpyxl")  # Specify openpyxl for .xlsx
            elif file_ext == "xls":
                df = pd.read_excel(file, engine="xlrd")  # Specify xlrd for .xls
            else:
                raise ValueError("Invalid file format. Please upload an Excel file (.xls or .xlsx).")

            for _, row in df.iterrows():
                student, _ = Student.objects.get_or_create(
                    register_number=row.get("Register Number", "").strip(),
                    defaults={"name": row.get("Student Name", "").strip()}
                )

                subject_name = row.get("Subject", "").strip()
                subject, _ = Subject.objects.get_or_create(subject_name=subject_name)

                Result.objects.create(
                    student=student,
                    semester=row.get("Semester", 1),
                    subject=subject,
                    grade=row.get("Grade", "").strip(),
                    earned_credits=row.get("Earned Credits", 0)
                )

            messages.success(request, "✅ File uploaded successfully!")
            return redirect("upload_results")

        except Exception as e:
            messages.error(request, f"❌ Error processing file: {e}")

    else:
        form = ResultUploadForm()

    return render(request, "upload_results.html", {"form": form})

