# Darwin Rincón — CV Web + CV Formato Harvard (Fuente Única)

Repositorio de fuente única (`data/cv.json`) que genera automáticamente:

1. **CV Web interactivo (`dist/index.html`)** — modo claro/oscuro, responsivo, proyectos destacados y botón de descarga directa del PDF.
2. **CV Formato Harvard ATS-friendly (`dist/CV_Darwin_Rincon_Harvard.pdf`)** — 1 página, una sola columna, texto 100% seleccionable y enlaces clicables.
3. **Vista HTML del formato Harvard (`dist/harvard.html`)** — lista para revisar o imprimir.

## Cómo actualizar tu CV en 2 pasos

1. Edita únicamente `data/cv.json` (por ejemplo, para agregar tu enlace de LinkedIn, un nuevo proyecto o un empleo).
2. Ejecuta:
   ```bash
   python -m unittest discover -s tests -v
   python scripts/build_cv.py
   ```

Los archivos actualizados se generan en `dist/`.

## Publicación gratuita en GitHub Pages

Al subir este repositorio como `DarGt/DarGt.github.io` (con GitHub Pages configurado en **GitHub Actions**), cada `git push` a `main` reconstruye y publica automáticamente tu CV Web y tu PDF en `https://dargt.github.io`.
