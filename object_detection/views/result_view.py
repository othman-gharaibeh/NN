from django.shortcuts import get_object_or_404, render

from object_detection.models import Prediction


def result_view(request, pk):
    prediction = get_object_or_404(Prediction, pk=pk)
    history = Prediction.objects.filter(
        confidence__isnull=False,
    ).order_by('-created_at')[:10]
    return render(
        request,
        'object_detection/result.html',
        {'prediction': prediction, 'history': history},
    )
