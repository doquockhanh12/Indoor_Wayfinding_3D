from django.urls import path, include
from django.views.generic import TemplateView
from django.http import HttpResponseForbidden
def restricted_page(template, role):
    def page(request):
        u=request.user
        if not u.is_authenticated or u.role!=role or u.is_staff or u.is_superuser: return HttpResponseForbidden("Forbidden")
        return TemplateView.as_view(template_name=template)(request)
    return page
urlpatterns = [path('api/', include('accounts.urls')), path('api/', include('wayfinding.urls')), path('', TemplateView.as_view(template_name='guest.html')), path('admin-console/', restricted_page('admin.html','ADMIN')), path('login/', TemplateView.as_view(template_name='login.html')), path('reset/', TemplateView.as_view(template_name='reset.html')), path('owner/', restricted_page('owner.html','SUPERADMIN'))]

