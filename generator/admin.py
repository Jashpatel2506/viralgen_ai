from django.contrib import admin
from .models import GenerationJob

@admin.register(GenerationJob)
class GenerationJobAdmin(admin.ModelAdmin):
    list_display = ['id', 'brief_short', 'platform', 'persona', 'status', 'created_at', 'duration_seconds']
    list_filter = ['status', 'platform', 'persona', 'created_at']
    search_fields = ['brief', 'id']
    readonly_fields = ['id', 'created_at', 'started_at', 'completed_at', 'enhanced_prompt', 'generated_copy', 'image_filename']

    def brief_short(self, obj):
        return obj.brief[:60] + '...' if len(obj.brief) > 60 else obj.brief
    brief_short.short_description = 'Brief'
