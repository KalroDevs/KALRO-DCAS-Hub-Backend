# apps/core/pagination.py
"""
Custom pagination classes for KALRO Advisory System.
"""
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination for API responses.
    """
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 1000
    
    def get_paginated_response(self, data):
        return Response({
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'current_page': self.page.number,
            'total_pages': self.page.paginator.num_pages,
            'page_size': self.get_page_size(self.request),
            'results': data
        })
    
    def get_paginated_response_schema(self, schema):
        return {
            'type': 'object',
            'properties': {
                'count': {
                    'type': 'integer',
                    'description': 'Total number of items',
                },
                'next': {
                    'type': 'string',
                    'format': 'uri',
                    'nullable': True,
                    'description': 'URL of next page',
                },
                'previous': {
                    'type': 'string',
                    'format': 'uri',
                    'nullable': True,
                    'description': 'URL of previous page',
                },
                'current_page': {
                    'type': 'integer',
                    'description': 'Current page number',
                },
                'total_pages': {
                    'type': 'integer',
                    'description': 'Total number of pages',
                },
                'page_size': {
                    'type': 'integer',
                    'description': 'Number of items per page',
                },
                'results': schema,
            },
        }


class LargeResultsSetPagination(StandardResultsSetPagination):
    """Pagination for large datasets."""
    page_size = 100
    max_page_size = 5000


class SmallResultsSetPagination(StandardResultsSetPagination):
    """Pagination for small datasets (e.g., dropdowns)."""
    page_size = 25
    max_page_size = 100


class NoPagination(PageNumberPagination):
    """Disable pagination for endpoints that need all results."""
    page_size = None
    
    def paginate_queryset(self, queryset, request, view=None):
        return None
    
    def get_paginated_response(self, data):
        return Response(data)