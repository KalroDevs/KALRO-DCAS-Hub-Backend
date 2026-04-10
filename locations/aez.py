# apps/locations/migrations/XXXX_create_agro_ecological_zones.py
from django.db import migrations


def create_agro_ecological_zones(apps, schema_editor):
    """Create the standard KALRO agro-ecological zones."""
    AgroEcologicalZone = apps.get_model('locations', 'AgroEcologicalZone')
    
    zones = [
        {
            'code': 'I',
            'name': 'Zone I - Humid',
            'category': 'HUMID',
            'description': 'High rainfall zone with humid conditions. Suitable for tea, coffee, pyrethrum.',
            'annual_rainfall_min_mm': 1200,
            'annual_rainfall_max_mm': 2500,
            'avg_temp_min_celsius': 12,
            'avg_temp_max_celsius': 18,
            'growing_season_days': 365,
            'altitude_min_meters': 1800,
            'altitude_max_meters': 2500,
            'coverage_percent_of_kenya': 5,
            'display_order': 1,
            'primary_farming_systems': ['Dairy farming', 'Tea plantation', 'Coffee estate'],
            'soil_characteristics': 'Deep, well-drained volcanic soils, high organic matter',
            'climate_risks': ['Frost', 'Hailstorms', 'Landslides'],
        },
        {
            'code': 'II',
            'name': 'Zone II - Sub-humid',
            'category': 'SUB_HUMID',
            'description': 'Sub-humid zone with reliable rainfall. Suitable for maize, beans, potatoes.',
            'annual_rainfall_min_mm': 1000,
            'annual_rainfall_max_mm': 1500,
            'avg_temp_min_celsius': 14,
            'avg_temp_max_celsius': 22,
            'growing_season_days': 270,
            'altitude_min_meters': 1500,
            'altitude_max_meters': 2000,
            'coverage_percent_of_kenya': 12,
            'display_order': 2,
            'primary_farming_systems': ['Mixed farming', 'Dairy', 'Horticulture'],
            'soil_characteristics': 'Fertile volcanic and clay loam soils',
            'climate_risks': ['Occasional drought', 'Hailstorms'],
        },
        {
            'code': 'III',
            'name': 'Zone III - Semi-humid',
            'category': 'SEMI_HUMID',
            'description': 'Semi-humid zone with moderate rainfall. Suitable for maize, wheat, beans.',
            'annual_rainfall_min_mm': 800,
            'annual_rainfall_max_mm': 1200,
            'avg_temp_min_celsius': 16,
            'avg_temp_max_celsius': 24,
            'growing_season_days': 240,
            'altitude_min_meters': 1200,
            'altitude_max_meters': 1800,
            'coverage_percent_of_kenya': 18,
            'display_order': 3,
            'primary_farming_systems': ['Mixed farming', 'Wheat production', 'Livestock'],
            'soil_characteristics': 'Clay loam and sandy loam soils',
            'climate_risks': ['Drought', 'Erratic rainfall'],
        },
        {
            'code': 'IV',
            'name': 'Zone IV - Semi-arid',
            'category': 'SEMI_ARID',
            'description': 'Semi-arid zone with low rainfall. Suitable for drought-tolerant crops, livestock.',
            'annual_rainfall_min_mm': 500,
            'annual_rainfall_max_mm': 800,
            'avg_temp_min_celsius': 18,
            'avg_temp_max_celsius': 28,
            'growing_season_days': 180,
            'altitude_min_meters': 800,
            'altitude_max_meters': 1500,
            'coverage_percent_of_kenya': 25,
            'display_order': 4,
            'primary_farming_systems': ['Ranching', 'Sorghum/Millet farming', 'Agro-pastoralism'],
            'soil_characteristics': 'Sandy loam and clay soils, prone to erosion',
            'climate_risks': ['Drought', 'Floods', 'Soil erosion'],
        },
        {
            'code': 'V',
            'name': 'Zone V - Arid',
            'category': 'ARID',
            'description': 'Arid zone with very low rainfall. Primarily suitable for pastoralism.',
            'annual_rainfall_min_mm': 300,
            'annual_rainfall_max_mm': 500,
            'avg_temp_min_celsius': 20,
            'avg_temp_max_celsius': 32,
            'growing_season_days': 120,
            'altitude_min_meters': 400,
            'altitude_max_meters': 1000,
            'coverage_percent_of_kenya': 22,
            'display_order': 5,
            'primary_farming_systems': ['Pastoralism', 'Irrigated farming', 'Wildlife tourism'],
            'soil_characteristics': 'Sandy soils, low organic matter, saline in places',
            'climate_risks': ['Severe drought', 'Desertification', 'Flash floods'],
        },
        {
            'code': 'VI',
            'name': 'Zone VI - Very Arid',
            'category': 'VERY_ARID',
            'description': 'Very arid zone with minimal rainfall. Limited to pastoralism.',
            'annual_rainfall_min_mm': 150,
            'annual_rainfall_max_mm': 300,
            'avg_temp_min_celsius': 22,
            'avg_temp_max_celsius': 35,
            'growing_season_days': 60,
            'altitude_min_meters': 200,
            'altitude_max_meters': 600,
            'coverage_percent_of_kenya': 12,
            'display_order': 6,
            'primary_farming_systems': ['Nomadic pastoralism', 'Camels', 'Goats'],
            'soil_characteristics': 'Sandy and stony soils, very low fertility',
            'climate_risks': ['Extreme drought', 'Heat stress', 'Sand storms'],
        },
        {
            'code': 'VII',
            'name': 'Zone VII - Desert',
            'category': 'DESERT',
            'description': 'Desert zone with negligible rainfall. Very limited agricultural potential.',
            'annual_rainfall_min_mm': 0,
            'annual_rainfall_max_mm': 150,
            'avg_temp_min_celsius': 24,
            'avg_temp_max_celsius': 38,
            'growing_season_days': 0,
            'altitude_min_meters': 100,
            'altitude_max_meters': 500,
            'coverage_percent_of_kenya': 6,
            'display_order': 7,
            'primary_farming_systems': ['Nomadic pastoralism', 'Oasis farming'],
            'soil_characteristics': 'Sandy desert soils, saline, extremely low fertility',
            'climate_risks': ['Extreme heat', 'Water scarcity', 'Dust storms'],
        },
    ]
    
    for zone_data in zones:
        AgroEcologicalZone.objects.get_or_create(
            code=zone_data['code'],
            defaults=zone_data
        )


def remove_agro_ecological_zones(apps, schema_editor):
    """Remove agro-ecological zones."""
    AgroEcologicalZone = apps.get_model('locations', 'AgroEcologicalZone')
    AgroEcologicalZone.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ('locations', '0001_initial'),  # Update with actual previous migration
        ('agriculture', '0001_initial'),  # If agriculture app exists
    ]
    
    operations = [
        migrations.RunPython(
            create_agro_ecological_zones,
            remove_agro_ecological_zones
        ),
    ]