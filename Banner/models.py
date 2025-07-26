from django.db import models
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator
from django.utils.text import slugify
from Core.models import BaseModel

class BannerCarousel(BaseModel):
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    is_active = models.BooleanField(default=True)
    button_text = models.CharField(max_length=50, default="Shop Now")
    
    class Meta:
        verbose_name = "Banner Carousel"
        verbose_name_plural = "Banner Carousels"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class BannerImage(BaseModel):
    banner = models.ForeignKey(
        BannerCarousel,
        on_delete=models.CASCADE,
        related_name='images'
    )
    link_url = models.URLField(max_length=200, blank=True, null=True)
    image = models.ImageField(
        upload_to='banners/%Y/%m/%d/',
        validators=[
            FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']),
        ]
    )
    alt_text = models.CharField(max_length=100, blank=True)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Banner Image"
        verbose_name_plural = "Banner Images"
        unique_together = ['banner', 'order']
    
    def save(self, *args, **kwargs):
        if not self.alt_text:
            self.alt_text = f"{self.banner.title} - Image {self.order}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.banner.title} - Image {self.order}"

class BannerFeature(BaseModel):
    banner = models.ForeignKey(
        BannerCarousel,
        on_delete=models.CASCADE,
        related_name='features'
    )
    title = models.CharField(max_length=100)
    image = models.ImageField(
        upload_to='banner_features/%Y/%m/%d/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
        blank=True,
        null=True
    )
    link_url = models.URLField(max_length=200, blank=True, null=True)
    order = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Banner Feature"
        verbose_name_plural = "Banner Features"
        unique_together = ['banner', 'order']
    

    def __str__(self):
        return f"{self.banner.title} - {self.title}"

class BannerStatistic(BaseModel):
    banner = models.ForeignKey(
        BannerCarousel,
        on_delete=models.CASCADE,
        related_name='statistics'  # Changed from 'features' to avoid conflict
    )
    title = models.CharField(max_length=100)
    image = models.ImageField(
        upload_to='banner_statistics/%Y/%m/%d/',  # Changed path
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
        blank=True,
        null=True
    )
    link_url = models.URLField(max_length=200, blank=True, null=True)
    order = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Banner Statistic"
        verbose_name_plural = "Banner Statistics"  # Fixed verbose names
        unique_together = ['banner', 'order']
    
    def __str__(self):
        return f"{self.banner.title} - {self.title}"