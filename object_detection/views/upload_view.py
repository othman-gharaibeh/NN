from django.shortcuts import redirect, render
from rest_framework.decorators import api_view

from object_detection.ml.classifier import classify_image
from object_detection.models import Prediction


@api_view(['GET', 'POST'])
def upload_view(request):
    if request.method == 'POST' and request.FILES.get('image'):
        prediction = Prediction.objects.create(image=request.FILES['image'])
        label, confidence = classify_image(prediction.image.path)
        prediction.label = label
        prediction.confidence = confidence
        prediction.save(update_fields=['label', 'confidence'])
        return redirect('result', pk=prediction.pk)

    return render(request, 'object_detection/upload.html')
