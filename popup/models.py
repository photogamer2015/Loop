from django.db import models


class Track(models.Model):
    user_name = models.CharField(max_length=80)
    title = models.CharField(max_length=160)
    original_video = models.FileField(upload_to='videos/', blank=True)
    source_url = models.URLField(blank=True)
    audio = models.FileField(upload_to='audio/', blank=True)
    favorite = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Playlist(models.Model):
    user_name = models.CharField(max_length=80)
    name = models.CharField(max_length=120)
    tracks = models.ManyToManyField(Track, blank=True, related_name='playlists')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
