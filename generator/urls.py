from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/jobs/submit/', views.submit_job, name='submit_job'),
    path('api/jobs/<uuid:job_id>/status/', views.job_status, name='job_status'),
    path('api/jobs/history/', views.job_history, name='job_history'),
    path('api/config/', views.personas_config, name='personas_config'),
    path('api/health/', views.health_check, name='health_check'),
]
