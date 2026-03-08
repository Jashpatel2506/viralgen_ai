"""
ViralGen AI Views
- Week 1: Copy generation endpoint
- Week 2: Image prompt enhancement  
- Week 3: Async job submission + polling endpoint
- Week 4: History endpoint, unified JSON response
"""
import json
import logging
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import GenerationJob
from .personas import BRAND_PERSONAS, PLATFORM_TEMPLATES

logger = logging.getLogger('generator')


def index(request):
    """Serve the main SPA frontend."""
    return render(request, 'generator/index.html', {
        'personas': BRAND_PERSONAS,
        'platforms': PLATFORM_TEMPLATES,
    })


@csrf_exempt
@require_http_methods(["POST"])
def submit_job(request):
    """
    Week 3: Main generation endpoint.
    Accepts brief, returns Job ID immediately.
    Actual work happens in Celery worker.
    """
    try:
        body = json.loads(request.body)
        brief = body.get('brief', '').strip()
        platform = body.get('platform', 'instagram')
        persona = body.get('persona', 'professional')

        if not brief:
            return JsonResponse({'error': 'Brief is required'}, status=400)
        if len(brief) > 500:
            return JsonResponse({'error': 'Brief must be under 500 characters'}, status=400)
        if platform not in PLATFORM_TEMPLATES:
            return JsonResponse({'error': f'Invalid platform. Choose from: {list(PLATFORM_TEMPLATES.keys())}'}, status=400)
        if persona not in BRAND_PERSONAS:
            return JsonResponse({'error': f'Invalid persona. Choose from: {list(BRAND_PERSONAS.keys())}'}, status=400)

        # Create job record
        job = GenerationJob.objects.create(
            brief=brief,
            platform=platform,
            persona=persona,
            status='pending',
        )

        # Dispatch to Celery worker (non-blocking)
        from .tasks import generate_content_task
        generate_content_task.delay(str(job.id))

        logger.info(f"Job submitted: {job.id} | {platform}/{persona} | '{brief[:50]}'")

        return JsonResponse({
            'job_id': str(job.id),
            'status': 'pending',
            'message': 'Job queued. Poll /api/jobs/<job_id>/status/ for updates.',
        }, status=202)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON body'}, status=400)
    except Exception as e:
        logger.error(f"Submit job error: {e}", exc_info=True)
        return JsonResponse({'error': 'Internal server error'}, status=500)


@require_http_methods(["GET"])
def job_status(request, job_id):
    """
    Week 3: Polling endpoint.
    Frontend polls this until status == 'completed' or 'failed'.
    """
    try:
        job = get_object_or_404(GenerationJob, id=job_id)
        return JsonResponse(job.to_response_dict())
    except Exception as e:
        logger.error(f"Job status error: {e}")
        return JsonResponse({'error': 'Job not found'}, status=404)


@require_http_methods(["GET"])
def job_history(request):
    """
    Week 4: History endpoint - returns paginated list of all jobs.
    """
    try:
        page_num = int(request.GET.get('page', 1))
        per_page = int(request.GET.get('per_page', 20))
        platform_filter = request.GET.get('platform')
        persona_filter = request.GET.get('persona')
        status_filter = request.GET.get('status')

        jobs = GenerationJob.objects.all()
        if platform_filter:
            jobs = jobs.filter(platform=platform_filter)
        if persona_filter:
            jobs = jobs.filter(persona=persona_filter)
        if status_filter:
            jobs = jobs.filter(status=status_filter)

        paginator = Paginator(jobs, per_page)
        page = paginator.get_page(page_num)

        return JsonResponse({
            'jobs': [job.to_response_dict() for job in page],
            'total': paginator.count,
            'pages': paginator.num_pages,
            'current_page': page_num,
        })
    except Exception as e:
        logger.error(f"History error: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def personas_config(request):
    """Return available personas and platforms for frontend."""
    return JsonResponse({
        'personas': {k: {
            'name': v['name'],
            'emoji': v['emoji'],
            'description': v['description'],
            'tone_keywords': v['tone_keywords'],
        } for k, v in BRAND_PERSONAS.items()},
        'platforms': {k: {
            'name': v['name'],
            'emoji': v['emoji'],
        } for k, v in PLATFORM_TEMPLATES.items()},
    })


@require_http_methods(["GET"])
def health_check(request):
    """Health check endpoint for monitoring."""
    from django.db import connection
    db_ok = True
    try:
        connection.ensure_connection()
    except Exception:
        db_ok = False

    return JsonResponse({
        'status': 'ok' if db_ok else 'degraded',
        'db': 'ok' if db_ok else 'error',
        'service': 'ViralGen AI',
        'version': '1.0.0',
    })
