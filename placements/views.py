from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    ApplicationStatusForm,
    CompanyProfileForm,
    CompanySignUpForm,
    JobForm,
    StudentProfileForm,
    StudentSignUpForm,
)
from .models import Application, CompanyProfile, Job, StudentProfile


def is_student(user):
    return user.is_authenticated and user.is_student


def is_company(user):
    return user.is_authenticated and user.is_company


def home(request):
    jobs = Job.objects.filter(is_active=True).select_related('company')

    query = request.GET.get('q', '').strip()
    location = request.GET.get('location', '').strip()
    if query:
        jobs = jobs.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(company__company_name__icontains=query))
    if location:
        jobs = jobs.filter(location__icontains=location)

    filtered_for_student = False
    if request.user.is_authenticated and request.user.is_student:
        profile = get_object_or_404(StudentProfile, user=request.user)
        jobs = [job for job in jobs if job.is_eligible_for(profile)]
        filtered_for_student = True

    stats = {
        'active_jobs': Job.objects.filter(is_active=True).count(),
        'companies': CompanyProfile.objects.count(),
        'students': StudentProfile.objects.count(),
    }

    return render(request, 'placements/home.html', {
        'jobs': jobs,
        'filtered_for_student': filtered_for_student,
        'query': query,
        'location': location,
        'stats': stats,
    })


def companies_list(request):
    companies = CompanyProfile.objects.all()
    return render(request, 'placements/companies_list.html', {'companies': companies})


def company_detail(request, pk):
    company = get_object_or_404(CompanyProfile, pk=pk)
    jobs = company.jobs.filter(is_active=True)
    return render(request, 'placements/company_detail.html', {'company': company, 'jobs': jobs})


def about(request):
    return render(request, 'placements/about.html')


def signup_choice(request):
    return render(request, 'placements/signup_choice.html')


def student_signup(request):
    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your student account has been created.')
            return redirect('dashboard')
    else:
        form = StudentSignUpForm()
    return render(request, 'placements/student_signup.html', {'form': form})


def company_signup(request):
    if request.method == 'POST':
        form = CompanySignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your company account has been created.')
            return redirect('dashboard')
    else:
        form = CompanySignUpForm()
    return render(request, 'placements/company_signup.html', {'form': form})


@login_required
def dashboard(request):
    user = request.user
    if user.is_student:
        profile = get_object_or_404(StudentProfile, user=user)
        applications = profile.applications.select_related('job', 'job__company')
        return render(request, 'placements/student_dashboard.html', {
            'profile': profile,
            'applications': applications,
        })
    elif user.is_company:
        profile = user.company_profile
        jobs = profile.jobs.all()
        return render(request, 'placements/company_dashboard.html', {
            'profile': profile,
            'jobs': jobs,
        })
    else:
        jobs = Job.objects.select_related('company').all()
        applications = Application.objects.select_related('student', 'job').all()
        return render(request, 'placements/tpo_dashboard.html', {
            'jobs': jobs,
            'applications': applications,
        })


def job_detail(request, pk):
    job = get_object_or_404(Job.objects.select_related('company'), pk=pk)
    already_applied = False
    is_eligible = True
    if request.user.is_authenticated and request.user.is_student:
        profile = get_object_or_404(StudentProfile, user=request.user)
        already_applied = Application.objects.filter(student=profile, job=job).exists()
        is_eligible = job.is_eligible_for(profile)
    return render(request, 'placements/job_detail.html', {
        'job': job,
        'already_applied': already_applied,
        'is_eligible': is_eligible,
    })


@login_required
@user_passes_test(is_student, login_url='login')
def apply_job(request, pk):
    job = get_object_or_404(Job, pk=pk, is_active=True)
    profile = get_object_or_404(StudentProfile, user=request.user)
    if not job.is_eligible_for(profile):
        messages.error(request, "You don't meet the eligibility criteria for this job.")
        return redirect('job_detail', pk=pk)
    _, created = Application.objects.get_or_create(student=profile, job=job)
    if created:
        messages.success(request, f'Applied to {job.title} successfully.')
    else:
        messages.info(request, 'You have already applied to this job.')
    return redirect('job_detail', pk=pk)


@login_required
@user_passes_test(is_student, login_url='login')
def edit_student_profile(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('dashboard')
    else:
        form = StudentProfileForm(instance=profile)
    return render(request, 'placements/edit_profile.html', {'form': form})


@login_required
@user_passes_test(is_company, login_url='login')
def edit_company_profile(request):
    profile = request.user.company_profile
    if request.method == 'POST':
        form = CompanyProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Company profile updated.')
            return redirect('dashboard')
    else:
        form = CompanyProfileForm(instance=profile)
    return render(request, 'placements/edit_profile.html', {'form': form})


@login_required
@user_passes_test(is_company, login_url='login')
def post_job(request):
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = request.user.company_profile
            job.save()
            messages.success(request, 'Job posted.')
            return redirect('dashboard')
    else:
        form = JobForm()
    return render(request, 'placements/job_form.html', {'form': form, 'title': 'Post a Job'})


@login_required
@user_passes_test(is_company, login_url='login')
def edit_job(request, pk):
    job = get_object_or_404(Job, pk=pk, company=request.user.company_profile)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated.')
            return redirect('dashboard')
    else:
        form = JobForm(instance=job)
    return render(request, 'placements/job_form.html', {'form': form, 'title': 'Edit Job'})


@login_required
@user_passes_test(is_company, login_url='login')
def job_applicants(request, pk):
    job = get_object_or_404(Job, pk=pk, company=request.user.company_profile)
    applications = job.applications.select_related('student', 'student__user')
    return render(request, 'placements/job_applicants.html', {'job': job, 'applications': applications})


@login_required
@user_passes_test(is_company, login_url='login')
def update_application_status(request, pk):
    application = get_object_or_404(Application, pk=pk, job__company=request.user.company_profile)
    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, 'Application status updated.')
    return redirect('job_applicants', pk=application.job.pk)
