from django.utils import timezone
from django.shortcuts import render
from django.conf import settings

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        allowed_paths = ['/maisallover/', '/static/', '/media/']

        # 1. Check if the flag is ON
        if getattr(settings, 'MAINTENANCE_MODE', False):
            
            # 2. Check the timer
            end_time = getattr(settings, 'MAINTENANCE_END_TIME', None)
            now = timezone.now()

            # If current time is LESS than end_time, show maintenance page
            if end_time and now < end_time:
                if not any(request.path.startswith(path) for path in allowed_paths):
                    return render(request, 'maintenance.html', {
                        'end_time': end_time.isoformat()
                    }, status=503)
            
            # If current time is GREATER than end_time, it falls through 
            # and proceeds to the normal response below.

        response = self.get_response(request)
        return response