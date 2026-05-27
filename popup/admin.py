from django.contrib import admin

from .models import Playlist, Track


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ('title', 'user_name', 'favorite', 'created_at')
    list_filter = ('favorite', 'created_at')
    search_fields = ('title', 'user_name')


@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ('name', 'user_name', 'created_at')
    search_fields = ('name', 'user_name')

# Register your models here.
