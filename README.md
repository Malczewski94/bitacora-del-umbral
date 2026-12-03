# Bitácora del Umbral

Desarrollo un blog sobre **juegos de rol y la aplicación de tecnología para preparar, organizar y mejorar mis partidas**, como proyecto final de Python y Django. Comparto consejos de dirección, recursos de mesa y formas de usar herramientas digitales en mis campañas. Implemento todas las operaciones de publicaciones desde la interfaz web, además del panel administrativo.

## Qué implementé

- Listo publicaciones y abro cada entrada mediante una URL con slug.
- Creo, edito y elimino mis publicaciones desde formularios web.
- Cargo imágenes opcionales; si no agrego una imagen, muestro una portada alternativa en el listado.
- Creo mi cuenta, inicio sesión y cierro sesión mediante POST con protección CSRF.
- Consulto y edito mi perfil, mi biografía y mi avatar; también cambio mi contraseña.
- Protejo las operaciones de escritura con `@login_required` y compruebo la autoría en la vista.
- Busco por título o contenido, filtro por categoría y navego resultados paginados.
- Muestro un mensaje cuando no encuentro coincidencias.
- Adapto el diseño a pantallas pequeñas, incluyo etiquetas en formularios y mantengo el foco visible para navegar con teclado.
- Genero contenido de ejemplo sin incluir cuentas ni contraseñas predeterminadas.

## Tecnologías que utilizo

| Componente | Mi elección |
| --- | --- |
| Lenguaje | Python 3.12 o 3.13 |
| Framework | Django 5.2 LTS |
| Base de datos local | SQLite |
| Plantillas | Django Templates + HTML |
| Diseño | CSS propio, sin dependencias de CDN |
| Imágenes | Pillow |
| Configuración | python-decouple y variables de entorno |
| Zona horaria | America/Argentina/Buenos_Aires; incluyo tzdata para Windows |
| Pruebas | Django TestCase y GitHub Actions |

Fijo las versiones exactas de mis dependencias en `requirements.txt`, generado con `python -m pip freeze` desde mi entorno virtual del proyecto.

## Cómo instalo y ejecuto mi proyecto

### 1. Obtengo el código

Necesito Git y Python 3.12 o 3.13 instalados. Clono mi repositorio y entro a la carpeta:

```bash
git clone https://github.com/Malczewski94/bitacora-del-umbral.git
cd bitacora-del-umbral
```

### 2. Creo y activo mi entorno virtual

En **Windows PowerShell** ejecuto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si uso Python 3.13, reemplazo `-3.12` por `-3.13`. Si mi política de PowerShell impide activar el entorno, puedo usar CMD con `.venv\Scripts\activate.bat` o reemplazar `python` por `.\.venv\Scripts\python.exe` en los comandos siguientes, sin cambiar la política del sistema.

En **Linux o macOS** ejecuto:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalo mis dependencias

```bash
python -m pip install -r requirements.txt
```

### 4. Preparo mi configuración local

```bash
python scripts/configure_env.py
```

Con este comando creo `.env` a partir de `.env.example` y genero una `SECRET_KEY` aleatoria. Si ya tengo un `.env`, lo conservo. Nunca subo este archivo ni su clave al repositorio.

En `.env.example` documento estas variables:

| Variable | Cómo la utilizo |
| --- | --- |
| `SECRET_KEY` | Genero una clave propia con el script; no dejo una clave real en el ejemplo. |
| `DEBUG` | Uso `True` para mi ejecución local. |
| `ALLOWED_HOSTS` | Uso `127.0.0.1,localhost` para mi servidor local. |

### 5. Preparo mi base de datos

```bash
python manage.py migrate
```

Incluyo las migraciones de `posts` y `accounts` en el repositorio. No necesito ejecutar `makemigrations` para instalarlo.

### 6. Inicio mi servidor

```bash
python manage.py runserver
```

Abro **http://127.0.0.1:8000/**. Desde **Creo mi cuenta** registro mi usuario y comienzo a publicar. No necesito un superusuario para usar el blog.

Uso `Ctrl+C` para detener mi servidor.

## Cómo pruebo el proyecto desde cero

No incluyo `db.sqlite3` ni `media/`: reconstruyo la base con `migrate` y cargo mis imágenes desde la interfaz. Django crea los directorios de media cuando guardo una imagen.

Después de registrar mi cuenta, puedo crear tres entradas de ejemplo. Reemplazo `mi_usuario` por el nombre que elegí:

```bash
python manage.py seed_demo --username mi_usuario
```

Genero dos publicaciones con imágenes PNG originales de ejemplo y una sin imagen. Puedo repetir el comando sin duplicar las entradas existentes. No creo usuarios ni contraseñas con este comando. Si elimino una entrada de ejemplo, puedo regenerarla al ejecutarlo de nuevo.

Incluyo una guía práctica de preparación de sesiones, un tutorial de Python y una lista de preparación de partidas. Mantengo el script ejecutable en [`examples/indice_campana.py`](examples/indice_campana.py) y mi recurso de mesa en [`examples/plantilla_sesion.md`](examples/plantilla_sesion.md). El comando conserva las entradas existentes; no sobrescribo cambios que haya hecho desde el blog.

Para generar un índice de mis notas Markdown, ejecuto `python examples/indice_campana.py mi-campana`. Creo primero esa carpeta con mis notas; uso `--actualizar` solo si quiero reemplazar un índice anterior. No modifico las notas originales.

Sigo este recorrido de comprobación:

1. Sin iniciar sesión, abro el listado y el detalle de una publicación.
2. Intento abrir `/publicaciones/nueva/` y compruebo que llego al login.
3. Registro una cuenta, entro a mi perfil y modifico mi nombre, biografía y avatar.
4. Creo una publicación con una imagen JPG, PNG, WebP o GIF de hasta 5 MB.
5. Creo otra publicación sin imagen y compruebo su listado y su detalle.
6. Edito la primera publicación, reemplazo o quito su imagen y guardo.
7. Abro la confirmación de eliminación; compruebo que la entrada sigue existiendo hasta confirmar por POST.
8. Busco una palabra del título, otra del contenido y otra inexistente.
9. Cierro sesión, ingreso de nuevo y compruebo mis publicaciones.
10. Registro una segunda cuenta e intento editar o eliminar una entrada de la primera mediante su URL: recibo 404 y la entrada no cambia.

## Cómo accedo al administrador

Si quiero revisar el panel de Django, creo mi propia cuenta administrativa:

```bash
python manage.py createsuperuser
```

Luego ingreso a **http://127.0.0.1:8000/admin/** con los datos que acabo de elegir. No publico credenciales en el README.

## Cómo ejecuto mis pruebas

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity 2
```

Incluyo 35 pruebas automáticas. Verifico lectura anónima, CRUD, carga/reemplazo/eliminación de imágenes, formularios inválidos y envíos vacíos, límites de tamaño y formato en imágenes y avatares, autoría, CSRF, escape de HTML, slugs únicos, registro, login/logout, redirecciones, perfil/avatar, cambio de contraseña, búsqueda, filtros, paginación y datos de ejemplo. Incluyo casos transaccionales de limpieza: reemplazo, eliminación, rollback, referencias compartidas, borrado en cascada y fallos de almacenamiento. Uso contraseñas ficticias exclusivamente dentro de las bases temporales de prueba; no corresponden a ninguna cuenta real.

Configuro GitHub Actions para ejecutar los controles y las pruebas con Python 3.12 y 3.13 en cada push o pull request.

## Cómo organicé mi código

| Ruta | Qué guardo allí |
| --- | --- |
| `config/` | Configuración, URLs principales y entradas WSGI/ASGI |
| `posts/` | Modelo Post, formularios, vistas, admin, pruebas y migraciones |
| `posts/management/commands/seed_demo.py` | Mi generación opcional de entradas de ejemplo |
| `core/` | Mi limpieza de imágenes después del commit y sus pruebas transaccionales |
| `examples/` | Mi script de índice de campaña y mi plantilla de sesión |
| `posts/data/demo_posts.json` | Mis artículos de ejemplo sobre rol y tecnología aplicada |
| `accounts/` | Registro, perfiles, avatar, pruebas y migraciones |
| `templates/` | Mi plantilla base, páginas y componentes reutilizables |
| `static/` | Mis estilos y mi favicon |
| `scripts/configure_env.py` | Mi preparación segura del archivo `.env` |
| `.github/workflows/tests.yml` | Mi comprobación automática en GitHub |

## Mis decisiones de implementación

- Mantengo pública la lectura y exijo sesión para publicar y editar el perfil.
- Limito la edición y eliminación web de una entrada a su autor, incluso si otro usuario conoce la URL.
- Asigno el autor desde `request.user`; no acepto un autor enviado por el formulario.
- Uso POST y CSRF para las operaciones que modifican datos; uso GET solamente para mostrar la confirmación de eliminación.
- Conservo el slug al editar el título para no romper los enlaces existentes.
- Guardo las rutas con `BASE_DIR`; no incluyo rutas absolutas de mi equipo.
- Configuro `STATIC_URL`, `STATIC_ROOT`, `MEDIA_URL` y `MEDIA_ROOT`. Sirvo media durante el desarrollo cuando `DEBUG=True`.
- Dejo el contenido como texto y uso el escape de Django para evitar ejecutar HTML enviado en publicaciones.
- No incluyo recuperación de contraseña por correo ni servicios externos: puedo cambiar mi contraseña desde una sesión iniciada.
- Al reemplazar o quitar una imagen o avatar, o eliminar su registro, elimino el archivo anterior después de confirmar la transacción. Conservo archivos todavía referenciados por otra publicación o perfil. Si falla el almacenamiento, registro el error sin revertir el cambio de datos. No hago un barrido de archivos huérfanos históricos; una carga nueva seguida de un rollback puede requerir limpieza posterior.
- Preparo esta entrega para ejecución local. Para publicarla en un servidor, configuraría HTTPS, `DEBUG=False`, hosts concretos, almacenamiento de media y un servidor WSGI/ASGI de producción.

## Mi historial de trabajo

Registro mi progreso en commits separados: inicio la configuración, implemento el blog, incorporo pruebas y contenido de ejemplo, y completo la documentación y la validación final.

## Autor

Soy **Tonny Malczewski**. Desarrollo este proyecto como mi entrega final del curso de Python.

Mi perfil de GitHub: [Malczewski94](https://github.com/Malczewski94).

## Qué verifiqué antes de publicar

El 3 de diciembre de 2026 comprobé mi proyecto con Python 3.12.16 y las dependencias fijadas en `requirements.txt`:

- Instalé las dependencias en un entorno virtual nuevo desde una copia limpia del repositorio.
- Generé `.env`, apliqué todas las migraciones y comprobé que no quedan cambios de modelos sin migración.
- Ejecuté las 35 pruebas automáticas y obtuve un resultado satisfactorio.
- Inicié `runserver` y comprobé respuestas HTTP 200 para la portada, mi CSS, el favicon y las dos imágenes de ejemplo.
- Revisé que mi historial no incluya `.env`, la base SQLite, imágenes cargadas, entornos virtuales ni cachés de Python.

Ejecuto mis comprobaciones de GitHub Actions con Python 3.12 y 3.13; mi validación local corresponde a Python 3.12.

En esta revisión no pude completar la inspección visual en escritorio y móvil: el navegador disponible no permite abrir los archivos locales. No incluyo capturas ni presento esa comprobación como realizada.
