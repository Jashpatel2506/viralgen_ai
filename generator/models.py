"""
ViralGen AI Models - Week 4: History logging and persistence
"""
import uuid
from django.db import models


class GenerationJob(models.Model):
    """Tracks every async generation job (Week 3 + Week 4)."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    PLATFORM_CHOICES = [
        ('instagram', 'Instagram'),
        ('linkedin', 'LinkedIn'),
        ('twitter', 'Twitter / X'),
        ('facebook', 'Facebook'),
    ]

    PERSONA_CHOICES = [
        ('professional', 'Professional'),
        ('witty', 'Witty'),
        ('urgent', 'Urgent'),
        ('inspirational', 'Inspirational'),
        ('luxury', 'Luxury'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    brief = models.TextField(help_text="Original user brief")
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default='instagram')
    persona = models.CharField(max_length=20, choices=PERSONA_CHOICES, default='professional')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Prompt Enhancer output (Week 2)
    enhanced_prompt = models.TextField(blank=True, null=True)

    # Generated assets (Week 4)
    generated_copy = models.JSONField(blank=True, null=True)
    image_filename = models.CharField(max_length=255, blank=True, null=True)
    image_provider = models.CharField(max_length=50, blank=True, null=True)

    # Error tracking
    error_message = models.TextField(blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Generation Job'
        verbose_name_plural = 'Generation Jobs'

    def __str__(self):
        return f"Job {str(self.id)[:8]} | {self.platform} | {self.persona} | {self.status}"

    @property
    def image_url(self):
        if self.image_filename:
            return f"/media/generated/{self.image_filename}"
        return None

    @property
    def duration_seconds(self):
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

    def to_response_dict(self):
        return {
            "job_id": str(self.id),
            "status": self.status,
            "brief": self.brief,
            "platform": self.platform,
            "persona": self.persona,
            "enhanced_prompt": self.enhanced_prompt,
            "copy": self.generated_copy,
            "image_url": self.image_url,
            "image_provider": self.image_provider,
            "error": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "duration_seconds": self.duration_seconds,
        }
