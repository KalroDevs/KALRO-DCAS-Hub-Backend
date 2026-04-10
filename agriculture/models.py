# apps/agriculture/models.py
from django.db import models
from core.models import BaseModel

class CropCategory(BaseModel):
    """Crop categories for classification."""
    
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    
    class Meta:
        verbose_name_plural = "Crop Categories"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class CropType(BaseModel):
    """Enhanced crop type with growth stage rules."""    
    name = models.CharField(max_length=100, unique=True, db_index=True)
    scientific_name = models.CharField(max_length=100, blank=True)
    crop_image = models.ImageField(upload_to='crops/', max_length=255, blank=True)
    crop_category = models.ForeignKey(
        CropCategory,
        on_delete=models.PROTECT,
        related_name='crops',
        null=True,
        blank=True
    )
    
    class Meta:
        ordering = ['crop_category', 'name']
        verbose_name = "Crop Value Chain"
        verbose_name_plural = "Crops Value Chain"
    
    def __str__(self):
        return self.name


class CropVariety(BaseModel):
    """Specific crop varieties/cultivars."""    
    MATURITY_CHOICES = [
        ('EARLY', 'Early'),
        ('MEDIUM', 'Medium'),
        ('LATE', 'Late'),
    ]
    
    crop_type = models.ForeignKey(
        CropType,
        on_delete=models.CASCADE,
        related_name='varieties'
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, blank=True)
    maturity_period = models.CharField(
        max_length=20,
        choices=MATURITY_CHOICES,
        blank=True
    )
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "Crop Varieties"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class LivestockCategory(BaseModel):
    """Livestock categories."""
    
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "Livestock Categories"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class LivestockType(BaseModel):
    """Livestock types supported by KALRO."""
    
    name = models.CharField(max_length=100, unique=True, db_index=True)
    scientific_name = models.CharField(max_length=100, blank=True)
    livestock_category = models.ForeignKey(
        LivestockCategory,
        on_delete=models.PROTECT,
        related_name='livestock',
        null=True,
        blank=True
    )
    
    class Meta:
        ordering = ['livestock_category__name', 'name']
        verbose_name = "Livestock Type"
        verbose_name_plural = "Livestock Types"
    
    def __str__(self):
        return self.name


class LivestockBreed(BaseModel):
    """Specific livestock breeds."""
    
    livestock_type = models.ForeignKey(
        LivestockType,
        on_delete=models.CASCADE,
        related_name='breeds'
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['livestock_type', 'name']
        ordering = ['livestock_type__name', 'name']
        verbose_name = "Livestock Breed"
        verbose_name_plural = "Livestock Breeds"
    
    def __str__(self):
        return f"{self.livestock_type.name} - {self.name}"