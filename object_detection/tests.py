from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import Http404, HttpResponse
from django.test import RequestFactory, TestCase, override_settings

from object_detection.models import Prediction
from object_detection.views.result_view import result_view
from object_detection.views.upload_view import upload_view


class PredictionViewsTests(TestCase):
    def setUp(self):
        self.media_dir = TemporaryDirectory()
        self.media_settings = override_settings(MEDIA_ROOT=self.media_dir.name)
        self.media_settings.enable()

    def tearDown(self):
        self.media_settings.disable()
        self.media_dir.cleanup()

    def test_upload_page_renders_form(self):
        request = RequestFactory().get('/')
        with patch(
            'object_detection.views.upload_view.render',
            return_value=HttpResponse('upload'),
        ) as render_template:
            response = upload_view(request)

        self.assertEqual(response.status_code, 200)
        render_template.assert_called_once()
        rendered_request, template_name = render_template.call_args.args
        self.assertIs(rendered_request._request, request)
        self.assertEqual(template_name, 'object_detection/upload.html')

    @patch('object_detection.views.upload_view.classify_image', return_value=('Cat', 0.7))
    def test_post_saves_prediction_then_redirects_to_result(self, classify_image):
        request = RequestFactory().post(
            '/',
            {'image': SimpleUploadedFile('cat.jpg', b'image bytes', content_type='image/jpeg')},
        )
        response = upload_view(request)

        prediction = Prediction.objects.get()
        classify_image.assert_called_once_with(prediction.image.path)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], f'/result/{prediction.pk}/')
        self.assertEqual(prediction.confidence_percent, 70)

    def test_result_view_provides_prediction_and_recent_history(self):
        for index in range(11):
            Prediction.objects.create(
                image=SimpleUploadedFile(f'image-{index}.jpg', b'image bytes'),
                label='Cat',
                confidence=0.7,
            )
        prediction = Prediction.objects.first()
        request = RequestFactory().get(f'/result/{prediction.pk}/')

        with patch(
            'object_detection.views.result_view.render',
            return_value=HttpResponse('result'),
        ) as render_template:
            response = result_view(request, pk=prediction.pk)

        self.assertEqual(response.status_code, 200)
        template_context = render_template.call_args.args[2]
        self.assertEqual(template_context['prediction'], prediction)
        self.assertEqual(len(template_context['history']), 10)

    def test_unknown_prediction_returns_404(self):
        request = RequestFactory().get('/result/9999/')
        with self.assertRaises(Http404):
            result_view(request, pk=9999)
