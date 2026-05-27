from django.urls import path

from . import views

app_name = 'popup'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('registro/', views.signup_view, name='signup'),
    path('salir/', views.forget_name, name='forget_name'),
    path('canciones/<int:track_id>/editar/', views.update_track, name='update_track'),
    path('canciones/<int:track_id>/eliminar/', views.delete_track, name='delete_track'),
    path('canciones/<int:track_id>/favorito/', views.toggle_favorite, name='toggle_favorite'),
    path('playlists/crear/', views.create_playlist, name='create_playlist'),
    path('playlists/agregar/', views.add_to_playlist, name='add_to_playlist'),
]
