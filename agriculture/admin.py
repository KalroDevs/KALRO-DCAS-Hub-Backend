# apps/agriculture/admin.py
from django.contrib import admin
from .models import (
    CropCategory, CropType, CropVariety,
    LivestockCategory, LivestockType, LivestockBreed
)


@admin.register(CropCategory)
class CropCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active']
    search_fields = ['name']


@admin.register(CropType)
class CropTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'scientific_name', 'crop_category', 'is_active']
    list_filter = ['crop_category', 'is_active']
    search_fields = ['name', 'scientific_name']


@admin.register(CropVariety)
class CropVarietyAdmin(admin.ModelAdmin):
    list_display = ['name',  'maturity_period', 'is_active']
    list_filter = ['crop_type', 'maturity_period', 'is_active']
    search_fields = ['name', 'crop_type__name']
    autocomplete_fields = ['crop_type']


@admin.register(LivestockCategory)
class LivestockCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active']
    search_fields = ['name']


@admin.register(LivestockType)
class LivestockTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'scientific_name', 'livestock_category', 'is_active']
    list_filter = ['livestock_category', 'is_active']
    search_fields = ['name', 'scientific_name']
    autocomplete_fields = ['livestock_category']


@admin.register(LivestockBreed)
class LivestockBreedAdmin(admin.ModelAdmin):
    list_display = ['name', 'livestock_type', 'is_active']
    list_filter = ['livestock_type', 'is_active']
    search_fields = ['name', 'livestock_type__name']
    autocomplete_fields = ['livestock_type']

