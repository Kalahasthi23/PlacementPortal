from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Application, CompanyProfile, Job, StudentProfile, User


class StudentSignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    branch = forms.ChoiceField(choices=StudentProfile.Branch.choices)
    graduation_year = forms.IntegerField(min_value=2000, max_value=2100)
    cgpa = forms.DecimalField(max_digits=4, decimal_places=2, min_value=0, max_value=10)
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.STUDENT
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                branch=self.cleaned_data['branch'],
                graduation_year=self.cleaned_data['graduation_year'],
                cgpa=self.cleaned_data['cgpa'],
                phone=self.cleaned_data['phone'],
            )
        return user


class CompanySignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    company_name = forms.CharField(max_length=200)
    website = forms.URLField(required=False)
    description = forms.CharField(widget=forms.Textarea, required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.COMPANY
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            CompanyProfile.objects.create(
                user=user,
                company_name=self.cleaned_data['company_name'],
                website=self.cleaned_data['website'],
                description=self.cleaned_data['description'],
            )
        return user


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'location', 'package', 'min_cgpa', 'eligible_branches', 'deadline', 'is_active']
        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['branch', 'graduation_year', 'cgpa', 'phone', 'resume', 'skills']


class CompanyProfileForm(forms.ModelForm):
    class Meta:
        model = CompanyProfile
        fields = ['company_name', 'website', 'description', 'logo']


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['status']
