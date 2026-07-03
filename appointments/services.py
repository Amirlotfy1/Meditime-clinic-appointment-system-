from datetime import datetime, timedelta
from django.utils import timezone
from .models import Appointment
from django.db.models import Q

def get_available_slots(doctor, date_obj):
    weekday = date_obj.weekday()
    
    working_hours = doctor.working_hours.filter(weekday=weekday)
    if not working_hours.exists():
        return []
    
    booked_appointments = Appointment.objects.filter(
        doctor=doctor,
        start_at__date=date_obj,
        status__in=['pending', 'confirmed', 'completed']
    )
    
    slots = []
    
    for wh in working_hours:
        start_dt = timezone.make_aware(datetime.combine(date_obj, wh.start_time))
        end_dt = timezone.make_aware(datetime.combine(date_obj, wh.end_time))
        
        current_time = start_dt
        duration = timedelta(minutes=wh.slot_duration)
        
        while current_time + duration <= end_dt:
            slot_end = current_time + duration
            
            is_booked = booked_appointments.filter(
                Q(start_at__lt=slot_end) & Q(end_at__gt=current_time)
            ).exists()
            
            if not is_booked and current_time > timezone.now():
                slots.append({
                    'start': current_time,
                    'end': slot_end,
                    'time_str': current_time.strftime('%H:%M')
                })
            
            current_time += duration
            
    return slots
