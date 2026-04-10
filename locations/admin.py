# apps/locations/admin.py
from django.contrib import admin
from .models import (
    County, SubCounty, Ward, 
    AgroEcologicalZone, SoilType, ClimateZone
)


@admin.register(County)
class CountyAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'capital', 'population', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code', 'capital']
    ordering = ['name']


@admin.register(SubCounty)
class SubCountyAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'county', 'is_active']
    list_filter = ['county', 'is_active']
    search_fields = ['name', 'code', 'county__name']
    ordering = ['county__name', 'name']
    autocomplete_fields = ['county']


@admin.register(AgroEcologicalZone)
class AgroEcologicalZoneAdmin(admin.ModelAdmin):
    list_display = [
        'code', 'name', 'category', 'display_order',
        'annual_rainfall_min_mm', 'annual_rainfall_max_mm', 'is_active'
    ]
    list_filter = ['category', 'is_active']
    search_fields = ['code', 'name', 'description']
    filter_horizontal = ['suitable_crops', 'suitable_livestock']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'name', 'category', 'description', 'display_order')
        }),
        ('Climate Characteristics', {
            'fields': (
                'annual_rainfall_min_mm', 'annual_rainfall_max_mm',
                'avg_temp_min_celsius', 'avg_temp_max_celsius',
                'growing_season_days'
            )
        }),
        ('Geographic Characteristics', {
            'fields': ('altitude_min_meters', 'altitude_max_meters', 'coverage_percent_of_kenya')
        }),
        ('Agricultural Suitability', {
            'fields': ('suitable_crops', 'suitable_livestock', 'primary_farming_systems')
        }),
        ('Soil and Risks', {
            'fields': ('soil_characteristics', 'climate_risks')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    
    def get_rainfall_range(self, obj):
        return obj.rainfall_range
    get_rainfall_range.short_description = 'Rainfall Range'


@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'code', 'sub_county', 'get_county', 
        'get_aez_code', 'elevation_meters', 'is_active'
    ]
    list_filter = [
        'sub_county__county', 
        'agro_ecological_zone',
        'is_active'
    ]
    search_fields = ['name', 'code', 'sub_county__name']
    ordering = ['sub_county__county__name', 'sub_county__name', 'name']
    autocomplete_fields = ['sub_county', 'agro_ecological_zone']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'sub_county')
        }),
        ('Agro-Ecological Classification', {
            'fields': ('agro_ecological_zone',)
        }),
        ('Geographic Information', {
            'fields': (
                'centroid_latitude', 'centroid_longitude',
                'elevation_meters', 'area_sq_km'
            )
        }),
        ('Demographics', {
            'fields': ('population',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    
    def get_county(self, obj):
        return obj.sub_county.county.name
    get_county.short_description = 'County'
    get_county.admin_order_field = 'sub_county__county__name'
    
    def get_aez_code(self, obj):
        return obj.agro_ecological_zone.code if obj.agro_ecological_zone else '-'
    get_aez_code.short_description = 'AEZ'
    get_aez_code.admin_order_field = 'agro_ecological_zone__code'


@admin.register(SoilType)
class SoilTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'texture_class', 'drainage_class', 'ph_min', 'ph_max', 'is_active']
    list_filter = ['texture_class', 'drainage_class', 'is_active']
    search_fields = ['name', 'texture_class', 'description']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description')
        }),
        ('Physical Properties', {
            'fields': ('texture_class', 'drainage_class')
        }),
        ('Chemical Properties', {
            'fields': ('ph_min', 'ph_max', 'organic_matter_percent')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(ClimateZone)
class ClimateZoneAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'rainfall_min_mm', 'rainfall_max_mm',
        'temp_min_celsius', 'temp_max_celsius', 'growing_season_days', 'is_active'
    ]
    list_filter = ['is_active']
    search_fields = ['name', 'description']