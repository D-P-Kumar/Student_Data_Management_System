from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from .models import Student
from .forms import StudentForm

@login_required
def dashboard(request):
    total_students = Student.objects.count()
    recent_students = Student.objects.order_by('-created_at')[:5]
    
    # Get courses count
    courses_data = Student.objects.values('course').annotate(count=Count('course'))
    courses_count = courses_data.count()
    
    # Prepare data for Chart.js
    chart_labels = [item['course'] for item in courses_data]
    chart_data = [item['count'] for item in courses_data]
    
    context = {
        'total_students': total_students,
        'recent_students': recent_students,
        'courses_count': courses_count,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    }
    return render(request, 'dashboard.html', context)

@login_required
def student_list(request):
    query = request.GET.get('q')
    if query:
        students = Student.objects.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(course__icontains=query)
        ).order_by('-created_at')
    else:
        students = Student.objects.all().order_by('-created_at')
        
    paginator = Paginator(students, 10) # 10 students per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query': query,
    }
    return render(request, 'student_list.html', context)

@login_required
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully!')
            return redirect('student_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()
        
    context = {
        'form': form,
        'action': 'Add'
    }
    return render(request, 'student_form.html', context)

@login_required
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('student_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm(instance=student)
        
    context = {
        'form': form,
        'student': student,
        'action': 'Update'
    }
    return render(request, 'student_form.html', context)

@login_required
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully!')
        return redirect('student_list')
    # If GET request, redirect to list
    return redirect('student_list')
