# Como subir Loop a Render (GRATIS)

## Antes de empezar: que esperar

- **Costo**: $0. Render no te pide tarjeta de credito para el plan Free.
- **URL publica**: tu app tendra una direccion tipo `https://loop-xxxx.onrender.com`
- **Limitaciones del plan Free**:
  - La app se duerme tras 15 min sin uso. El primer visitante despues tarda 30-60s en cargar.
  - 100 GB de bandwidth al mes (mas que suficiente para empezar).
  - **Disco efimero**: los MP3 subidos por usuarios se borran cada vez que despliegues. La base de datos SQLite tambien. Esto es una limitacion real del plan gratuito.
  - **yt-dlp puede fallar**: YouTube bloquea IPs de Render. La conversion de URLs probablemente NO funcionara en produccion. Lo que SI funcionara es subir MP3/MP4 desde tu compu.

---

## PASO 1: Crear cuenta en GitHub (si no la tienes)

1. Ve a https://github.com/signup
2. Crea tu cuenta (gratis).

---

## PASO 2: Subir tu proyecto a GitHub

### Opcion A (facil, sin terminal): GitHub Desktop
1. Descarga **GitHub Desktop** desde https://desktop.github.com
2. Inicia sesion con tu cuenta.
3. File -> New repository...
   - Name: `loop`
   - Local path: elige la carpeta donde esta tu proyecto `loop_modificado`
   - Marca "Initialize this repository with a README"
   - Click "Create repository"
4. Mueve TODO el contenido de `loop_modificado` dentro de la nueva carpeta del repo.
5. En GitHub Desktop veras todos los cambios. Escribe un mensaje ("Primer commit") y click "Commit to main".
6. Click "Publish repository" (arriba a la derecha). Desmarca "Keep this code private" si quieres que sea publico. Click "Publish".

### Opcion B (terminal):
```bash
cd loop_modificado
git init
git add .
git commit -m "Primer commit"
git branch -M main
# Crea un repo nuevo en github.com llamado "loop" y luego:
git remote add origin https://github.com/TU_USUARIO/loop.git
git push -u origin main
```

---

## PASO 3: Crear cuenta en Render

1. Ve a https://render.com
2. Click "Get Started" -> "Sign up with GitHub" (lo mas facil).
3. Autoriza Render para acceder a tus repos.

---

## PASO 4: Desplegar la app

Render leera el archivo `render.yaml` que ya esta en el proyecto.

1. En el dashboard de Render, click "New +" (arriba a la derecha) -> **"Blueprint"**.
2. Conecta el repositorio `loop` que acabas de subir.
3. Render detectara `render.yaml` automaticamente. Click "Apply".
4. Espera 3-5 minutos mientras instala todo y hace el primer build.
5. Cuando termine, veras tu URL publica arriba: `https://loop-xxxx.onrender.com`. Compartela!

---

## PASO 5: Verificar que funciona

1. Abre la URL en tu navegador.
2. Crea una cuenta.
3. Sube un MP3 desde tu compu (esto SI debe funcionar).
4. Reproducelo.

Si la URL de YouTube falla con error tipo "Sign in to confirm...", es lo esperado: YouTube bloquea las IPs de Render. La parte de subir archivos MP3/MP4 sigue funcionando perfecto.

---

## Como actualizar la app despues

Cada vez que hagas un cambio en tu codigo y subas a GitHub (commit + push), Render lo detecta y redespliega automaticamente. No tienes que hacer nada extra en Render.

**Importante**: cada redeploy borra los MP3 subidos y la base de datos (db.sqlite3). Es limitacion del plan gratuito.

---

## Problemas comunes

**"Application failed to respond"**: la app esta durmiendo. Espera 30-60 segundos y recarga.

**Build falla con "ffmpeg not found"**: Render incluye ffmpeg por defecto en el runtime de Python. Si falla, ve a tu servicio en Render -> Environment -> agrega la variable `APT_PACKAGES` con valor `ffmpeg`.

**"DisallowedHost"**: revisa que `RENDER_EXTERNAL_HOSTNAME` este definida (Render la pone sola).

**Quiero que los archivos NO se borren**: necesitas conectar Cloudflare R2 o similar. Pidemelo y te lo configuro.
