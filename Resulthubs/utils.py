import pandas as pd
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from .models import Student, Result, Subject

def process_result_sheet(file):
    """
    Process the uploaded Excel file and save the student results to the database.
    """
    try:
        df = pd.read_excel(file)

        for _, row in df.iterrows():
            # Extract and validate data
            register_number = str(row.get("Register Number", "")).strip()
            student_name = str(row.get("Student Name", "")).strip()
            subject_code = str(row.get("Subject Code", "")).strip()
            subject_name = str(row.get("Subject", "")).strip()
            grade = str(row.get("Grade", "")).strip()
            semester = int(row.get("Semester", 1))
            earned_credits = int(row.get("Earned Credits", 0))

            if not register_number or not subject_name or not grade:
                continue  # Skip rows with missing essential fields

            # Get or create student
            student, _ = Student.objects.get_or_create(
                register_number=register_number,
                defaults={"name": student_name}
            )

            # Get or create subject
            subject, _ = Subject.objects.get_or_create(
                subject_code=subject_code,
                defaults={"subject_name": subject_name}
            )

            # Save result
            Result.objects.create(
                student=student,
                semester=semester,
                subject=subject,
                grade=grade,
                earned_credits=earned_credits
            )

    except Exception as e:
        print(f"Error processing result sheet: {e}")


def generate_marksheet(student):
    """
    Generate a PDF marksheet for a given student.
    """
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{student.register_number}_marksheet.pdf"'

    p = canvas.Canvas(response)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, 800, "Student Marksheet")

    p.setFont("Helvetica", 12)
    p.drawString(50, 770, f"Name: {student.name}")
    p.drawString(50, 750, f"Register Number: {student.register_number}")

    y_position = 720
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y_position, "Semester | Subject | Grade | Earned Credits")
    p.setFont("Helvetica", 12)
    
    for result in student.result_set.all():
        y_position -= 20
        p.drawString(50, y_position, f"{result.semester} | {result.subject.subject_name} | {result.grade} | {result.earned_credits}")

    p.showPage()
    p.save()
    return response

