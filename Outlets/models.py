from django.db import models
from Core.models import BaseModel

class OutletModalImage(BaseModel):
    title = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to='modal_images/')
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return self.title or f"Image {self.pk}"

    @classmethod
    def get_active_modal(cls):
        """Get the first active modal"""
        return cls.objects.filter(is_active=True).first()

    class Meta:
        verbose_name = "Outlet Modal Image"
        verbose_name_plural = "Outlet Modal Images"
        ordering = ['-created_at']  # Show latest first