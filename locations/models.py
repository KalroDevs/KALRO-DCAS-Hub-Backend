# apps/locations/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import BaseModel


class County(BaseModel):
    """Kenya Counties - First level administrative division."""
    
    name = models.CharField(max_length=100, unique=True, db_index=True)
    code = models.CharField(max_length=10, unique=True, help_text="KNBS County Code")
    capital = models.CharField(max_length=100, blank=True)
    population = models.IntegerField(null=True, blank=True)
    area_sq_km = models.FloatField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Counties"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class SubCounty(BaseModel):
    """Sub-Counties - Second level administrative division."""
    
    name = models.CharField(max_length=100, db_index=True)
    code = models.CharField(max_length=20, unique=True)
    county = models.ForeignKey(
        County,
        on_delete=models.PROTECT,
        related_name='sub_counties'
    )
    population = models.IntegerField(null=True, blank=True)
    area_sq_km = models.FloatField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Sub-Counties"
        unique_together = ['name', 'county']
        ordering = ['county__name', 'name']
    
    def __str__(self):
        return f"{self.name}, {self.county.name}"


class AgroEcologicalZone(BaseModel):
    """
    Agro-Ecological Zones (AEZ) - KARI/KALRO classification.
    Used for localized agricultural advisories and crop suitability.
    """
    
    ZONE_CATEGORIES = [
        ('HUMID', 'Humid'),
        ('SUB_HUMID', 'Sub-Humid'),
        ('SEMI_HUMID', 'Semi-Humid'),
        ('SEMI_ARID', 'Semi-Arid'),
        ('ARID', 'Arid'),
        ('VERY_ARID', 'Very Arid'),
        ('DESERT', 'Desert'),
    ]
    
    code = models.CharField(
        max_length=5,
        unique=True,
        db_index=True,
        help_text="Zone code (e.g., I, II, III, IV, V, VI, VII)"
    )
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Full zone name (e.g., Zone I - Humid)"
    )
    category = models.CharField(
        max_length=20,
        choices=ZONE_CATEGORIES,
        db_index=True,
        help_text="Zone category classification"
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed description of the agro-ecological zone"
    )
    
    # Climate characteristics
    annual_rainfall_min_mm = models.IntegerField(
        null=True,
        blank=True,
        help_text="Minimum annual rainfall in mm"
    )
    annual_rainfall_max_mm = models.IntegerField(
        null=True,
        blank=True,
        help_text="Maximum annual rainfall in mm"
    )
    avg_temp_min_celsius = models.FloatField(
        null=True,
        blank=True,
        help_text="Average minimum temperature in Celsius"
    )
    avg_temp_max_celsius = models.FloatField(
        null=True,
        blank=True,
        help_text="Average maximum temperature in Celsius"
    )
    
    # Agricultural characteristics
    growing_season_days = models.IntegerField(
        null=True,
        blank=True,
        help_text="Average length of growing season in days"
    )
    altitude_min_meters = models.IntegerField(
        null=True,
        blank=True,
        help_text="Minimum altitude in meters"
    )
    altitude_max_meters = models.IntegerField(
        null=True,
        blank=True,
        help_text="Maximum altitude in meters"
    )
    
    # Suitable activities
    suitable_crops = models.ManyToManyField(
        'agriculture.CropType',
        related_name='suitable_zones',
        blank=True,
        help_text="Crops suitable for this agro-ecological zone"
    )
    suitable_livestock = models.ManyToManyField(
        'agriculture.LivestockType',
        related_name='suitable_zones',
        blank=True,
        help_text="Livestock suitable for this agro-ecological zone"
    )
    
    # Farming systems
    primary_farming_systems = models.JSONField(
        default=list,
        blank=True,
        help_text="List of primary farming systems in this zone"
    )
    
    # Soil characteristics summary
    soil_characteristics = models.TextField(
        blank=True,
        help_text="General soil characteristics of this zone"
    )
    
    # Risk factors
    climate_risks = models.JSONField(
        default=list,
        blank=True,
        help_text="List of climate risks common in this zone (e.g., drought, frost)"
    )
    
    # Geographic coverage
    coverage_percent_of_kenya = models.FloatField(
        null=True,
        blank=True,
        help_text="Percentage of Kenya's land area covered by this zone"
    )
    
    # Display order
    display_order = models.IntegerField(
        default=1,
        help_text="Order for display in dropdowns and lists"
    )
    
    class Meta:
        verbose_name = "Agro-Ecological Zone"
        verbose_name_plural = "Agro-Ecological Zones"
        ordering = ['display_order', 'code']
    
    def __str__(self):
        return f"{self.code}: {self.name}"
    
    def get_suitable_crops_list(self):
        """Return list of suitable crop names."""
        return list(self.suitable_crops.values_list('name', flat=True))
    
    def get_suitable_livestock_list(self):
        """Return list of suitable livestock names."""
        return list(self.suitable_livestock.values_list('name', flat=True))
    
    @property
    def rainfall_range(self):
        """Return formatted rainfall range."""
        if self.annual_rainfall_min_mm and self.annual_rainfall_max_mm:
            return f"{self.annual_rainfall_min_mm} - {self.annual_rainfall_max_mm} mm"
        return "Not specified"
    
    @property
    def temperature_range(self):
        """Return formatted temperature range."""
        if self.avg_temp_min_celsius and self.avg_temp_max_celsius:
            return f"{self.avg_temp_min_celsius}°C - {self.avg_temp_max_celsius}°C"
        return "Not specified"


class Ward(BaseModel):
    """Wards - Third level administrative division."""
    
    name = models.CharField(max_length=100, db_index=True)
    code = models.CharField(max_length=20, unique=True)
    sub_county = models.ForeignKey(
        SubCounty,
        on_delete=models.PROTECT,
        related_name='wards'
    )
    
    # Foreign key to AgroEcologicalZone
    agro_ecological_zone = models.ForeignKey(
        AgroEcologicalZone,
        on_delete=models.PROTECT,
        related_name='wards',
        db_index=True,
        help_text="KALRO agro-ecological zone classification"
    )
    
    centroid_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Approximate center for weather queries"
    )
    centroid_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    elevation_meters = models.IntegerField(null=True, blank=True)
    population = models.IntegerField(null=True, blank=True)
    area_sq_km = models.FloatField(null=True, blank=True)
    
    class Meta:
        ordering = ['sub_county__county__name', 'sub_county__name', 'name']
    
    def __str__(self):
        return f"{self.name} Ward, {self.sub_county.name}"
    
    def get_full_location(self):
        """Return hierarchical location string."""
        return f"{self.name} Ward, {self.sub_county.name}, {self.sub_county.county.name} County"
    
    @property
    def county(self):
        return self.sub_county.county
    
    @property
    def agro_ecological_zone_code(self):
        """Return the AEZ code for quick reference."""
        return self.agro_ecological_zone.code if self.agro_ecological_zone else None
    
    @property
    def agro_ecological_zone_name(self):
        """Return the AEZ name for display."""
        return self.agro_ecological_zone.name if self.agro_ecological_zone else None


class SoilType(BaseModel):
    """Soil classification reference."""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    drainage_class = models.CharField(max_length=50, blank=True)
    texture_class = models.CharField(max_length=50, blank=True)
    ph_min = models.FloatField(null=True, blank=True)
    ph_max = models.FloatField(null=True, blank=True)
    organic_matter_percent = models.FloatField(null=True, blank=True)
    
    def __str__(self):
        return self.name


class ClimateZone(BaseModel):
    """Climate zone classification."""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    rainfall_min_mm = models.IntegerField(null=True, blank=True)
    rainfall_max_mm = models.IntegerField(null=True, blank=True)
    temp_min_celsius = models.FloatField(null=True, blank=True)
    temp_max_celsius = models.FloatField(null=True, blank=True)
    growing_season_days = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return self.name