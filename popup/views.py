from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .converter import ConversionError, convert_mp4_to_mp3
from .downloader import download_url_as_mp3
from .forms import LoopLoginForm, LoopSignUpForm
from .models import Playlist, Track


def _current_name(request):
    """Devuelve el identificador estable del usuario autenticado.

    Antes era un nombre escrito en la sesion. Ahora usamos el username del
    usuario autenticado (que con Google suele ser el email o un slug del email).
    Si por alguna razon esta vacio, caemos al email o al id.
    """
    user = request.user
    return user.get_username() or user.email or f'user-{user.id}'


def _display_name(request):
    """Nombre amistoso para mostrar en la UI."""
    user = request.user
    return (
        user.get_full_name()
        or user.first_name
        or user.get_username()
        or user.email
        or 'Usuario'
    )


def _wants_json(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def _track_payload(track):
    return {
        'id': track.id,
        'title': track.title,
        'favorite': track.favorite,
        'audio_url': track.audio.url if track.audio else '',
    }


@login_required
def home(request):
    name = _current_name(request)

    if request.method == 'POST' and request.POST.get('form_kind') == 'upload':
        uploaded_file = request.FILES.get('video')
        title = request.POST.get('title', '').strip()

        if not uploaded_file:
            messages.error(request, 'Selecciona un archivo MP4 o MP3.')
            return redirect('popup:home')

        file_name_lower = uploaded_file.name.lower()
        is_mp3 = file_name_lower.endswith('.mp3')
        is_mp4 = file_name_lower.endswith('.mp4')

        if not (is_mp3 or is_mp4):
            messages.error(request, 'Solo se aceptan archivos .mp4 o .mp3.')
            return redirect('popup:home')

        title = title or Path(uploaded_file.name).stem

        if is_mp3:
            # MP3 directo: lo guardamos como audio sin conversion.
            audio_dir = settings.MEDIA_ROOT / 'audio'
            audio_dir.mkdir(parents=True, exist_ok=True)
            output_name = f'{uuid4().hex}.mp3'
            output_path = audio_dir / output_name
            with open(output_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            track = Track.objects.create(
                user_name=name,
                title=title[:160],
                audio=f'audio/{output_name}',
            )
            messages.success(request, f'"{track.title}" ya esta lista para escuchar.')
            return redirect('popup:home')

        # MP4: pipeline original (guardar video + convertir a MP3).
        track = Track.objects.create(
            user_name=name,
            title=title[:160],
            original_video=uploaded_file,
        )

        output_name = f'{uuid4().hex}.mp3'
        output_path = settings.MEDIA_ROOT / 'audio' / output_name

        try:
            convert_mp4_to_mp3(track.original_video.path, output_path)
        except ConversionError as exc:
            track.delete()
            messages.error(request, f'No se pudo convertir el MP4: {exc}')
            return redirect('popup:home')

        track.audio.name = f'audio/{output_name}'
        track.save(update_fields=['audio'])
        messages.success(request, f'"{track.title}" ya esta lista para escuchar.')
        return redirect('popup:home')

    if request.method == 'POST' and request.POST.get('form_kind') == 'url':
        audio_url = request.POST.get('audio_url', '').strip()
        custom_title = request.POST.get('url_title', '').strip()

        if not audio_url:
            messages.error(request, 'Pega una URL para convertirla a MP3.')
            return redirect('popup:home')

        try:
            downloaded_title, audio_name = download_url_as_mp3(audio_url)
        except ConversionError as exc:
            messages.error(request, f'No se pudo convertir la URL: {exc}')
            return redirect('popup:home')

        track = Track.objects.create(
            user_name=name,
            title=(custom_title or downloaded_title)[:160],
            source_url=audio_url,
            audio=audio_name,
        )
        messages.success(request, f'"{track.title}" ya esta guardada desde la URL.')
        return redirect('popup:home')

    tracks = Track.objects.filter(user_name=name)
    playlists = Playlist.objects.filter(user_name=name).prefetch_related('tracks')

    return render(
        request,
        'popup/home.html',
        {
            'name': _display_name(request),
            'tracks': tracks,
            'favorite_tracks': tracks.filter(favorite=True),
            'playlists': playlists,
        },
    )


def forget_name(request):
    """Cierra sesion del usuario (mantiene compatibilidad con el boton 'Salir')."""
    auth_logout(request)
    return redirect('popup:login')


def login_view(request):
    """Login con usuario y contrasena. Tambien muestra el boton de Google."""
    if request.user.is_authenticated:
        return redirect('popup:home')

    if request.method == 'POST':
        form = LoopLoginForm(request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            next_url = request.GET.get('next') or request.POST.get('next') or 'popup:home'
            return redirect(next_url)
    else:
        form = LoopLoginForm(request)

    return render(request, 'popup/login.html', {'form': form})


def signup_view(request):
    """Registro con usuario (min 6) + contrasena (min 8)."""
    if request.user.is_authenticated:
        return redirect('popup:home')

    if request.method == 'POST':
        form = LoopSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Cuenta creada. Bienvenido a Loop, {user.username}.')
            return redirect('popup:home')
    else:
        form = LoopSignUpForm()

    return render(request, 'popup/signup.html', {'form': form})


@login_required
@require_POST
def toggle_favorite(request, track_id):
    name = _current_name(request)
    track = get_object_or_404(Track, id=track_id, user_name=name)
    track.favorite = not track.favorite
    track.save(update_fields=['favorite'])
    if _wants_json(request):
        return JsonResponse({'ok': True, 'track': _track_payload(track)})
    return redirect('popup:home')


@login_required
@require_POST
def update_track(request, track_id):
    name = _current_name(request)
    track = get_object_or_404(Track, id=track_id, user_name=name)
    title = request.POST.get('title', '').strip()

    if not title:
        if _wants_json(request):
            return JsonResponse({'ok': False, 'error': 'El nombre de la cancion no puede estar vacio.'}, status=400)
        messages.error(request, 'El nombre de la cancion no puede estar vacio.')
        return redirect('popup:home')

    track.title = title[:160]
    track.save(update_fields=['title'])
    if _wants_json(request):
        return JsonResponse({'ok': True, 'track': _track_payload(track)})
    messages.success(request, f'"{track.title}" fue actualizada.')
    return redirect('popup:home')


@login_required
@require_POST
def delete_track(request, track_id):
    name = _current_name(request)
    track = get_object_or_404(Track, id=track_id, user_name=name)
    title = track.title

    audio_path = Path(track.audio.path) if track.audio else None
    video_path = Path(track.original_video.path) if track.original_video else None
    track.delete()

    for file_path in (audio_path, video_path):
        if file_path and file_path.exists():
            file_path.unlink(missing_ok=True)

    if _wants_json(request):
        return JsonResponse({'ok': True, 'track_id': track_id})
    messages.success(request, f'"{title}" fue eliminada.')
    return redirect('popup:home')


@login_required
@require_POST
def create_playlist(request):
    name = _current_name(request)
    playlist_name = request.POST.get('playlist_name', '').strip()

    if playlist_name:
        playlist, _ = Playlist.objects.get_or_create(user_name=name, name=playlist_name[:120])
        if _wants_json(request):
            return JsonResponse({'ok': True, 'playlist': {'id': playlist.id, 'name': playlist.name}})
        messages.success(request, f'Playlist "{playlist_name}" creada.')
    else:
        if _wants_json(request):
            return JsonResponse({'ok': False, 'error': 'Ponle un nombre a tu playlist.'}, status=400)
        messages.error(request, 'Ponle un nombre a tu playlist.')

    return redirect('popup:home')


@login_required
@require_POST
def add_to_playlist(request):
    name = _current_name(request)
    track = get_object_or_404(Track, id=request.POST.get('track_id'), user_name=name)
    playlist = get_object_or_404(Playlist, id=request.POST.get('playlist_id'), user_name=name)
    playlist.tracks.add(track)
    if _wants_json(request):
        return JsonResponse({
            'ok': True,
            'track': _track_payload(track),
            'playlist': {'id': playlist.id, 'name': playlist.name},
        })
    messages.success(request, f'"{track.title}" agregada a "{playlist.name}".')
    return redirect('popup:home')
