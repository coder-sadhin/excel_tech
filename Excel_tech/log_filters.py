from django.utils.log import AdminEmailHandler
from django.core.cache import cache
import hashlib

class ThrottledAdminEmailHandler(AdminEmailHandler):
    def emit(self, record):
        # Generate a unique key based on the error message
        message = str(record.msg)
        key = f"admin_mail_throttle_{hashlib.md5(message.encode('utf-8')).hexdigest()}"

        # Check if this error exists in the cache (default timeout: 30 mins)
        if not cache.get(key):
            super().emit(record)
            # Store the key for 3600 seconds (1 hour) to prevent duplicate emails
            cache.set(key, True, timeout=3600)