from django.urls import path
from . import views
urlpatterns=[path('auth/session',views.session),path('auth/login',views.signin),path('auth/logout',views.signout),path('auth/password',views.password),path('auth/forgot',views.forgot),path('auth/reset',views.reset),path('owner/admins',views.admins),path('owner/admins/<int:pk>',views.admins),path('owner/admins/<int:pk>/reset',views.admins,{'action':'reset'})]
