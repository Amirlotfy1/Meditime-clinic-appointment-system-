from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.utils.dateparse import parse_date
from django.utils import timezone
from doctors.models import DoctorProfile
from .models import Appointment
from .services import get_available_slots
from datetime import date , datetime

def doctor_list(request):
    doctors = DoctorProfile.objects.filter(is_available=True).select_related('user', 'specialty')
    return render(request, 'doctors/list.html', {'doctors': doctors})

def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(DoctorProfile, pk=doctor_id)
    date_str = request.GET.get('date')
    
    if date_str:
        selected_date = parse_date(date_str) or date.today()
    else:
        selected_date = date.today()

    slots = get_available_slots(doctor, selected_date)
    
    context = {
        'doctor': doctor,
        'selected_date': selected_date.strftime('%Y-%m-%d'),
        'slots': slots,
        'today': date.today().strftime('%Y-%m-%d')
    }
    return render(request, 'doctors/detail.html', context)

@login_required
@transaction.atomic
def book_appointment(request, doctor_id):
    if request.method == 'POST':
        doctor = get_object_or_404(DoctorProfile, pk=doctor_id)
        start_str = request.POST.get('start_at')
        end_str = request.POST.get('end_at')
        notes = request.POST.get('notes', '')

        try:
            start_at = timezone.make_aware(datetime.fromisoformat(start_str))
            end_at = timezone.make_aware(datetime.fromisoformat(end_str))
            
            Appointment.objects.create(
                doctor=doctor,
                patient=request.user,
                start_at=start_at,
                end_at=end_at,
                notes=notes,
                status='confirmed'
            )
            messages.success(request, "Your appointment has been successfully booked!")
            return redirect('my_bookings')
            
        except (IntegrityError, ValueError):
            messages.error(request, "Error: This timeslot is no longer available. Please select another slot.")
            return redirect('doctor_detail', doctor_id=doctor.id)
            
    return redirect('doctor_list')

@login_required
def my_bookings(request):
    bookings = Appointment.objects.filter(patient=request.user).select_related('doctor__user', 'doctor__specialty')
    return render(request, 'appointments/my_bookings.html', {'bookings': bookings})
