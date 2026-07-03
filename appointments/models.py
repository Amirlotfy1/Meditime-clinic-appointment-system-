from django.db import models
from django.conf import settings
from django.db.models import Q, F
from doctors.models import DoctorProfile

class Appointment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )

    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='appointments')
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='patient_appointments')
    
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['start_at']
        constraints = [
            models.CheckConstraint(
                condition=Q(end_at__gt=F('start_at')),
                name='appointment_end_after_start'
            )
        ]
        indexes = [
            models.Index(fields=['doctor', 'start_at']),
            models.Index(fields=['patient', 'start_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"Appt: {self.patient.full_name} with Dr. {self.doctor.user.full_name} at {self.start_at}"