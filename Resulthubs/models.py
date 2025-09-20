from django.db import models

# Models
class IssueReport(models.Model):
    student_name = models.CharField(max_length=255)
    register_number = models.CharField(max_length=50)
    issue_description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_name} - {self.register_number}"


class Student(models.Model):
    name = models.CharField(max_length=255)
    register_number = models.CharField(max_length=50, unique=True)
    sgpa = models.FloatField(default=0.0)
    cgpa = models.FloatField(default=0.0)
    earned_credits = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.name} ({self.register_number})"


class Subject(models.Model):
    subject_code = models.CharField(max_length=20, unique=True)
    subject_name = models.CharField(max_length=255)

    def __str__(self):
        return self.subject_name


class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    semester = models.IntegerField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    grade = models.CharField(max_length=2)
    earned_credits = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.student.name} - {self.subject.subject_name} ({self.grade})"