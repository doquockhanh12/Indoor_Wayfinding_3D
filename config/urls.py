from django.urls import path, include
from django.views.generic import TemplateView
from django.shortcuts import render
from django.http import JsonResponse


def _error_response(request, template, status, message):
    if request.path.startswith('/api/'):
        return JsonResponse({'error': message}, status=status)
    return render(request, template, status=status)


def error_400(request, exception=None):
    return _error_response(request, '400.html', 400, 'Bad Request')


def error_403(request, exception=None):
    return _error_response(request, '403.html', 403, 'Forbidden')


def error_404(request, exception=None):
    return _error_response(request, '404.html', 404, 'Not Found')


def error_500(request):
    return _error_response(request, '500.html', 500, 'Internal Server Error')


def restricted_page(template, role):
    def page(request):
        u = request.user
        if not u.is_authenticated or u.role != role or u.is_staff or u.is_superuser:
            return render(request, '403.html', status=403)
        return TemplateView.as_view(template_name=template)(request)
    return page


urlpatterns = [
    path('api/', include('accounts.urls')),
    path('api/', include('wayfinding.urls')),
    path('', TemplateView.as_view(template_name='guest.html')),
    path('admin-console/', restricted_page('admin.html', 'ADMIN')),
    path('login/', TemplateView.as_view(template_name='login.html')),
    path('reset/', TemplateView.as_view(template_name='reset.html')),
    path('owner/', restricted_page('owner.html', 'SUPERADMIN')),
]

handler400 = error_400
handler403 = error_403
handler404 = error_404
handler500 = error_500
