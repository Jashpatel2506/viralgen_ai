"""
Celery Tasks - Week 3: Async Queue System
Image generation is slow (10-30s), so it runs in background workers.
"""
import logging
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger('generator')


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def generate_content_task(self, job_id: str):
    """
    Main async task: orchestrates prompt enhancement, copy generation,
    and image generation for a given job.
    
    Week 3: This runs in a Celery worker, NOT in the web process.
    The HTTP endpoint returns job_id immediately; client polls /api/jobs/<id>/status/
    """
    from .models import GenerationJob
    from .agents import PromptEnhancerAgent, CopyGeneratorAgent, ImageGeneratorAgent

    try:
        job = GenerationJob.objects.get(id=job_id)
        job.status = 'processing'
        job.started_at = timezone.now()
        job.save(update_fields=['status', 'started_at'])
        logger.info(f"[Job {job_id[:8]}] Started processing: {job.brief[:50]}")

        # Step 1: Enhance prompt (Week 2 - PromptEnhancerAgent)
        enhancer = PromptEnhancerAgent()
        enhanced_prompt = enhancer.enhance(job.brief, job.platform, job.persona)
        job.enhanced_prompt = enhanced_prompt
        job.save(update_fields=['enhanced_prompt'])
        logger.info(f"[Job {job_id[:8]}] Prompt enhanced")

        # Step 2: Generate marketing copy (Week 1 - CopyGeneratorAgent)
        copy_agent = CopyGeneratorAgent()
        copy_result = copy_agent.generate(job.brief, job.platform, job.persona)
        if copy_result['success']:
            job.generated_copy = copy_result['copy']
            job.save(update_fields=['generated_copy'])
        logger.info(f"[Job {job_id[:8]}] Copy generated")

        # Step 3: Generate image (Week 2 - ImageGeneratorAgent)
        img_agent = ImageGeneratorAgent()
        img_result = img_agent.generate(enhanced_prompt, job_id)
        if img_result['success']:
            job.image_filename = img_result['filename']
            job.image_provider = img_result['provider']
            job.save(update_fields=['image_filename', 'image_provider'])
        logger.info(f"[Job {job_id[:8]}] Image generated via {img_result.get('provider')}")

        # Step 4: Mark completed (Week 4)
        job.status = 'completed'
        job.completed_at = timezone.now()
        job.save(update_fields=['status', 'completed_at'])
        logger.info(f"[Job {job_id[:8]}] COMPLETED in {job.duration_seconds:.1f}s")

        return {"job_id": job_id, "status": "completed"}

    except GenerationJob.DoesNotExist:
        logger.error(f"Job {job_id} not found")
        return {"error": "Job not found"}

    except Exception as exc:
        logger.error(f"[Job {job_id[:8]}] FAILED: {exc}", exc_info=True)
        try:
            job = GenerationJob.objects.get(id=job_id)
            job.status = 'failed'
            job.error_message = str(exc)
            job.completed_at = timezone.now()
            job.save(update_fields=['status', 'error_message', 'completed_at'])
        except Exception:
            pass

        # Retry on transient errors
        raise self.retry(exc=exc)


@shared_task
def cleanup_old_jobs():
    """Periodic cleanup of old jobs (can be scheduled via Celery Beat)."""
    from .models import GenerationJob
    from django.utils import timezone
    from datetime import timedelta

    cutoff = timezone.now() - timedelta(days=30)
    deleted, _ = GenerationJob.objects.filter(created_at__lt=cutoff).delete()
    logger.info(f"Cleaned up {deleted} old jobs")
    return {"deleted": deleted}
