from django.utils import timezone
from django.shortcuts import render
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        allowed_paths = ['/maisallover/', '/static/', '/media/']

        # 1. Check if the flag is ON
        maintenance_mode = getattr(settings, 'MAINTENANCE_MODE', False)
        end_time = getattr(settings, 'MAINTENANCE_END_TIME', None)
        now = timezone.now()
        
        # Log maintenance mode status for debugging
        if maintenance_mode:
            logger.info(f"Maintenance mode is enabled. End time: {end_time}, Current time: {now}")

        # 2. Check if maintenance mode is active and within time window
        if maintenance_mode and end_time and now < end_time:
            if not any(request.path.startswith(path) for path in allowed_paths):
                logger.info(f"Showing maintenance page for path: {request.path}")
                return render(request, 'maintenance.html', {
                    'end_time': end_time.isoformat()
                }, status=503)
        
        # If maintenance mode is disabled or time has passed, proceed normally
        if maintenance_mode and (not end_time or now >= end_time):
            logger.info("Maintenance mode time has expired, proceeding normally")

        response = self.get_response(request)
        return response