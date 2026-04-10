# apps/core/logging.py
"""
Custom logging filters for KALRO Advisory System.
"""
import logging


class DPAAuditFilter(logging.Filter):
    """
    Filter to add DPA audit context to log records.
    """
    
    def filter(self, record):
        # Add default values if not present
        if not hasattr(record, 'user'):
            record.user = 'system'
        if not hasattr(record, 'action'):
            record.action = 'unknown'
        if not hasattr(record, 'ip'):
            record.ip = '0.0.0.0'
        return True