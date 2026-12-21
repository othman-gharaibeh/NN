from django.db import models


class Prediction(models.Model):
    image = models.ImageField(upload_to='predictions/')
    label = models.CharField(max_length=20, blank=True)
    confidence = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def confidence_percent(self):
        return round(self.confidence * 100)

    def __str__(self):
        return f'{self.label} ({self.confidence_percent}%)'
