from django.urls import path
from . import views
urlpatterns=[
 path('admin/buildings',views.buildings),path('admin/buildings/<int:bid>/floors',views.floors),path('admin/buildings/<int:bid>/imports',views.imports),path('admin/versions/<int:vid>',views.version),path('admin/versions/<int:vid>/publish',views.publish),path('admin/versions/<int:vid>/rollback',views.publish),
 path('admin/buildings/<int:bid>/connectors',views.connectors),path('admin/buildings/<int:bid>/features',views.features),path('admin/buildings/<int:bid>/labels/<str:fid>',views.labels),path('admin/buildings/<int:bid>/checkpoints',views.checkpoints),path('admin/checkpoints/<int:cid>',views.checkpoint),path('admin/checkpoints/<int:cid>/qr',views.qr),
 path('public/buildings',views.public_buildings),path('public/buildings/<int:bid>/floors',views.public_floors),path('public/buildings/<int:bid>/floors/<str:code>',views.public_floor),path('public/buildings/<int:bid>/search',views.search),path('public/buildings/<int:bid>/checkpoints',views.public_checkpoints),path('public/checkpoints/<int:cid>',views.public_checkpoint),path('public/routes',views.routes),path('public/routes/<int:rid>',views.route_detail)]
