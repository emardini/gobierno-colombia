# Cómo se publica el sitio

El sitio se publica solo. Cada cambio que entra a la rama `master` pone en marcha `.github/workflows/pages.yml`, que genera los archivos derivados y despliega todo en GitHub Pages. Suele tardar uno o dos minutos.

## Qué se genera y qué se actualiza a mano

| Archivo | Cómo se actualiza |
|---|---|
| Sitio navegable (`index.html` con `_sidebar.md`) | Muestra los archivos de `docs/` tal como están; no hay que generarlo |
| `completo.html`, `plan-completo` (PDF, texto y Markdown), `version-revisores` (página, PDF y Markdown) y `llms.txt` | Los arma `scripts/build-completo.py` en cada publicación. No se editan ni se guardan en el repositorio |
| `docs/resumen-ejecutivo.md`, `docs/preguntas-de-revisores.md` y `presentacion.html` | A mano. Cada uno dice con qué versión está al día |
| `README.md` (índice), `MAPA-NUCLEO-EJECUCION.md` y las figuras de `docs/img/` | A mano, cuando cambia una sección, su capa o lo que muestra la figura |

En cada *pull request*, `.github/workflows/comprobar.yml` corre la misma generación sin publicar. Falla si falta un archivo o un apartado citado, si una sección no está en el índice del README, si el mapa no coincide con la capa que declara cada sección, o si la presentación, el resumen o el README citan una cifra vigilada que ya no aparece en su fuente. Si un documento manual va atrasado frente al CHANGELOG, deja un aviso y no bloquea. No detecta todo: una frase vieja sin cifra solo la encuentra quien la lee.

## Al publicar una versión nueva

1. Anota el cambio en `CHANGELOG.md`. De ahí sale el número de versión de los archivos generados.
2. Relee el resumen, las preguntas y la presentación. Corrige lo que cambió y actualiza la línea "Al día con la versión".
3. Abre el *pull request* y espera la comprobación.

Para generar todo en tu computador: `pip install markdown` y `python3 scripts/build-completo.py`. Los PDF necesitan Chrome o Chromium.

## Si haces tu propia copia

1. En `index.html`, cambia la línea `repo:` por la ruta de tu repositorio. En `scripts/build-completo.py`, cambia `SITE` por la dirección de tu sitio.
2. En GitHub, entra a **Settings**, **Pages** y, en "Source", elige **GitHub Actions**.
3. Haz un cambio en `master`, o lanza el flujo a mano desde la pestaña **Actions**. El sitio queda en `https://TU-USUARIO.github.io/TU-REPO/`.

## Por qué Docsify y no Jekyll

Jekyll, que GitHub Pages usa por defecto, convierte cada `.md` en `.html` y rompería los enlaces internos del plan. Docsify muestra los `.md` directamente en el navegador. El archivo `.nojekyll`, vacío, le indica a Pages que no use Jekyll y que no ignore los archivos que empiezan por guion bajo, como `_sidebar.md`.
