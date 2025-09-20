from django.urls import path
from . import views

urlpatterns = [
    path("", views.signup, name="signup"),
    path("signin/", views.signin, name="signin"),
    path("signout/", views.signout, name="signout"),
    path("home/", views.home, name="home"),

    path("report/", views.report_view, name="report_view"),


    path('upload_results/', views.upload_results, name='upload_results'),
    path('result_summary/', views.result_summary, name='result_summary'),
    path('student_details/<int:student_id>/', views.student_details, name='student_details'),
    path('download_marksheet/<int:student_id>/', views.download_marksheet, name='download_marksheet'),
]
