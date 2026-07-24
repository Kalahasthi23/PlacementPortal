from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_choice, name='signup_choice'),
    path('signup/student/', views.student_signup, name='student_signup'),
    path('signup/company/', views.company_signup, name='company_signup'),
    path('login/', auth_views.LoginView.as_view(template_name='placements/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/edit/', views.edit_student_profile, name='edit_student_profile'),
    path('company/profile/edit/', views.edit_company_profile, name='edit_company_profile'),
    path('companies/', views.companies_list, name='companies_list'),
    path('companies/<int:pk>/', views.company_detail, name='company_detail'),
    path('about/', views.about, name='about'),
    path('jobs/<int:pk>/', views.job_detail, name='job_detail'),
    path('jobs/<int:pk>/apply/', views.apply_job, name='apply_job'),
    path('jobs/<int:pk>/edit/', views.edit_job, name='edit_job'),
    path('jobs/<int:pk>/applicants/', views.job_applicants, name='job_applicants'),
    path('jobs/post/', views.post_job, name='post_job'),
    path('applications/<int:pk>/status/', views.update_application_status, name='update_application_status'),
]
