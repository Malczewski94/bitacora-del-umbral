# Bitácora del Umbral

Desarrollo un blog sobre **juegos de rol**, como proyecto final de Python y Django. Comparto consejos de dirección, recursos de mesa y experiencias de mis campañas. Implemento todas las operaciones de publicaciones desde la interfaz web, además del panel administrativo.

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

## Instalación y ejecución

### 1. Obtener el código

Se requiere Git y Python 3.12 o 3.13. Clonar el repositorio y entrar en la carpeta del proyecto:

```bash
git clone https://github.com/Malczewski94/bitacora-del-umbral.git
cd bitacora-del-umbral
```

### 2. Crear y activar el entorno virtual

En **Windows PowerShell**:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Con Python 3.13, reemplazar `-3.12` por `-3.13`. Si la política de PowerShell impide activar el entorno, se puede usar CMD con `.venv\Scripts\activate.bat` o reemplazar `python` por `.\.venv\Scripts\python.exe` en los comandos siguientes, sin cambiar la política del sistema.

En **Linux o macOS**:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

### 4. Preparar la configuración local

```bash
python scripts/configure_env.py
```

El comando crea `.env` a partir de `.env.example` y genera una `SECRET_KEY` aleatoria. Si ya existe un `.env`, lo conserva. Este archivo y su clave no deben subirse al repositorio.

Las variables disponibles están documentadas en `.env.example`:

| Variable | Configuración |
| --- | --- |
| `SECRET_KEY` | Clave aleatoria generada por el script; el ejemplo no contiene una clave real. |
| `DEBUG` | `True` para la ejecución local. |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` para el servidor local. |

### 5. Preparar la base de datos

```bash
python manage.py migrate
```

Las migraciones de `posts` y `accounts` están incluidas en el repositorio. No es necesario ejecutar `makemigrations` para instalar el proyecto.

### 6. Iniciar el servidor

```bash
python manage.py runserver
```

Abrir **http://127.0.0.1:8000/** y seleccionar **Creo mi cuenta** para registrar un usuario y comenzar a publicar. No se necesita un superusuario para usar el blog.

Para detener el servidor, presionar `Ctrl+C`.

## Prueba del proyecto desde cero

El repositorio no incluye `db.sqlite3` ni `media/`. La base se reconstruye con `migrate` y las imágenes se cargan desde la interfaz. Django crea los directorios de media al guardar una imagen.

Después de registrar una cuenta, se pueden crear tres entradas de ejemplo. Reemplazar `mi_usuario` por el nombre de la cuenta registrada:

```bash
python manage.py seed_demo --username mi_usuario
```

El comando genera dos publicaciones con imágenes PNG originales de ejemplo y una sin imagen. Puede repetirse sin duplicar las entradas existentes ni sobrescribir sus cambios. No crea usuarios ni contraseñas. Si se elimina una entrada de ejemplo, se puede regenerar ejecutando el comando de nuevo.

Los artículos incluyen una guía de preparación de sesiones, una aventura en una estación abandonada y una lista de preparación de partidas. El recurso de mesa está disponible en [`examples/plantilla_sesion.md`](examples/plantilla_sesion.md).

Al actualizar una instalación anterior, ejecutar `python manage.py migrate`: las publicaciones de la categoría anterior pasan a **Aventuras** sin perder su contenido ni sus enlaces. Las entradas ya existentes se conservan y pueden editarse desde la web; los ejemplos nuevos se generan con `seed_demo`.

### Recorrido de comprobación manual

1. Sin iniciar sesión, abrir el listado y el detalle de una publicación.
2. Intentar abrir `/publicaciones/nueva/` y comprobar la redirección al login.
3. Registrar una cuenta, entrar al perfil y modificar el nombre, la biografía y el avatar.
4. Crear una publicación con una imagen JPG, PNG, WebP o GIF de hasta 5 MB.
5. Crear otra publicación sin imagen y comprobar su listado y su detalle.
6. Editar la primera publicación, reemplazar o quitar su imagen y guardar.
7. Abrir la confirmación de eliminación y comprobar que la entrada sigue existiendo hasta confirmar mediante el formulario POST.
8. Buscar una palabra del título, otra del contenido y otra inexistente.
9. Cerrar sesión, ingresar de nuevo y comprobar las publicaciones.
10. Registrar una segunda cuenta e intentar editar o eliminar una entrada de la primera mediante su URL: debe responder con 404 y conservar la entrada sin cambios.

## Acceso al administrador

Para revisar el panel de Django, crear una cuenta administrativa:

```bash
python manage.py createsuperuser
```

Luego ingresar a **http://127.0.0.1:8000/admin/** con las credenciales elegidas. No hay credenciales predeterminadas en el repositorio.

## Pruebas automáticas

Ejecutar desde la carpeta del proyecto, con el entorno virtual activo:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity 2
```

Las 37 pruebas automáticas verifican lectura anónima, CRUD, carga/reemplazo/eliminación de imágenes, formularios inválidos y envíos vacíos, límites de tamaño y formato en imágenes y avatares, autoría, CSRF, escape de HTML, slugs únicos, registro, login/logout, redirecciones, perfil/avatar, cambio de contraseña, búsqueda, filtros, paginación y datos de ejemplo. También cubren casos transaccionales de limpieza: reemplazo, eliminación, rollback, referencias compartidas, borrado en cascada y fallos de almacenamiento. Las contraseñas ficticias se utilizan exclusivamente dentro de las bases temporales de prueba y no corresponden a cuentas reales.

Las pruebas del administrador comprueban el ingreso y cierre de sesión del superusuario, el CRUD desde el panel, la creación de su perfil y el rechazo de visitantes y cuentas sin permisos de administración.

GitHub Actions ejecuta los controles y las pruebas con Python 3.12 y 3.13 en cada push o pull request.

## Cómo organicé mi código

| Ruta | Qué guardo allí |
| --- | --- |
| `config/` | Configuración, URLs principales y entradas WSGI/ASGI |
| `posts/` | Modelo Post, formularios, vistas, admin, pruebas y migraciones |
| `posts/management/commands/seed_demo.py` | Mi generación opcional de entradas de ejemplo |
| `core/` | Mi limpieza de imágenes después del commit y sus pruebas transaccionales |
| `examples/` | Mi plantilla de preparación de sesiones |
| `posts/data/demo_posts.json` | Mis artículos de ejemplo sobre juegos de rol |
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
- Ejecuté las 37 pruebas automáticas y obtuve un resultado satisfactorio.
- Inicié `runserver` y comprobé respuestas HTTP 200 para la portada, mi CSS, el favicon y las dos imágenes de ejemplo.
- Revisé que mi historial no incluya `.env`, la base SQLite, imágenes cargadas, entornos virtuales ni cachés de Python.

Ejecuto mis comprobaciones de GitHub Actions con Python 3.12 y 3.13; mi validación local corresponde a Python 3.12.

Revisé visualmente la vista HTML de lectura. Esa copia permite revisar el diseño, pero no crear cuentas ni guardar publicaciones: para probar esas funciones es necesario ejecutar Django siguiendo las instrucciones de instalación.

En la comprobación final validé también el acceso del superusuario mediante HTTP real, los listados del administrador, su perfil en el blog, la publicación web, la lectura anónima sin imagen, la búsqueda, el cierre de sesión y el rechazo de una cuenta normal en el administrador. Usé una base temporal y credenciales de prueba que no incluyo en el repositorio.
