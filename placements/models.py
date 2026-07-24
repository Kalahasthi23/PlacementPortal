from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'STUDENT', 'Student'
        COMPANY = 'COMPANY', 'Company'
        TPO = 'TPO', 'Placement Officer'

    username = models.CharField(
        max_length=15,
        unique=True,
        help_text='Required. 15 characters or fewer. Letters, digits and @/./+/-/_ only.',
        validators=[UnicodeUsernameValidator()],
        error_messages={'unique': 'A user with that username already exists.'},
    )
    role = models.CharField(max_length=10, choices=Role.choices)

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_company(self):
        return self.role == self.Role.COMPANY

    @property
    def is_tpo(self):
        return self.role == self.Role.TPO


class StudentProfile(models.Model):
    class Branch(models.TextChoices):
        DATA_SCIENCE = 'DATA_SCIENCE', 'Data Science'
        AI_ML = 'AI_ML', 'AI & ML'
        CYBERSECURITY = 'CYBERSECURITY', 'Cybersecurity'
        IT = 'IT', 'IT'
        CSE = 'CSE', 'CSE'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    branch = models.CharField(max_length=20, choices=Branch.choices)
    graduation_year = models.PositiveIntegerField()
    cgpa = models.DecimalField(max_digits=4, decimal_places=2)
    phone = models.CharField(max_length=15, blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    skills = models.CharField(max_length=300, blank=True, help_text='Comma-separated skills')

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.branch})'


class CompanyProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company_profile')
    company_name = models.CharField(max_length=200)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)

    def __str__(self):
        return self.company_name


class Job(models.Model):
    company = models.ForeignKey(CompanyProfile, on_delete=models.CASCADE, related_name='jobs')
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=150)
    package = models.DecimalField(max_digits=10, decimal_places=2, help_text='Annual CTC in LPA')
    min_cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    eligible_branches = models.CharField(max_length=300, help_text='Comma-separated branches, or "All"')
    deadline = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} @ {self.company.company_name}'

    def eligible_branch_list(self):
        return [b.strip() for b in self.eligible_branches.split(',')]

    def is_eligible_for(self, student_profile):
        if student_profile.cgpa < self.min_cgpa:
            return False
        branches = [b.strip().lower() for b in self.eligible_branch_list()]
        if 'all' in branches:
            return True
        return student_profile.branch.strip().lower() in branches


class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = 'APPLIED', 'Applied'
        SHORTLISTED = 'SHORTLISTED', 'Shortlisted'
        SELECTED = 'SELECTED', 'Selected'
        REJECTED = 'REJECTED', 'Rejected'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'job')
        ordering = ['-applied_at']

    def __str__(self):
        return f'{self.student} -> {self.job} ({self.status})'
