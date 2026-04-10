# apps/core/middleware.py
import logging
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger('dpa_audit')


class DataProtectionAuditMiddleware(MiddlewareMixin):
    """Middleware for logging access to PII."""
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """Log views that access sensitive data."""
        sensitive_paths = ['/api/farmers/', '/admin/farmers/farmer/']
        
        if any(path in request.path for path in sensitive_paths):
            if request.method == 'GET':
                logger.info(
                    f"PII_ACCESS | User: {request.user} | "
                    f"Path: {request.path} | "
                    f"IP: {request.META.get('REMOTE_ADDR')} | "
                    f"Timestamp: {timezone.now().isoformat()}"
                )
        return None


class RequestLoggingMiddleware(MiddlewareMixin):
    """Log all API requests for monitoring."""
    
    def process_request(self, request):
        request.start_time = timezone.now()
        return None
    
    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            duration = (timezone.now() - request.start_time).total_seconds()
            if duration > 1.0:  # Log slow requests
                logger.warning(
                    f"SLOW_REQUEST | {request.method} {request.path} | "
                    f"Duration: {duration:.2f}s | Status: {response.status_code}"
                )
        return response