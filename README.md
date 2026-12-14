# Darwin Rincón — CV Web & CV Formato Harvard Bilingüe (ES / EN)

Repositorio de fuente única (`data/cv.json` y `data/cv.en.json`) que genera automáticamente:

1. **CV Web interactivo en Español (`dist/index.html`) e Inglés (`dist/en.html`)** — modo claro/oscuro, selector `ES / EN`, proyectos destacados y descarga directa de ambos PDFs.
2. **CV Formato Harvard ATS-friendly (estrictamente 1 página):**
   - Español: `dist/CV_Darwin_Rincon_Harvard.pdf`
   - Inglés: `dist/CV_Darwin_Rincon_Harvard_EN.pdf`
3. **Vistas HTML imprimibles (`dist/harvard.html` y `dist/harvard-en.html`)**.

## Cómo actualizar tu CV en 2 pasos

1. Edita `data/cv.json` (Español) y/o `data/cv.en.json` (Inglés).
2. Ejecuta pruebas y regenera todo:
   ```bash
   python -m unittest discover -s tests -v
   python scripts/build_cv.py
   ```

Las pruebas automatizadas verifican que no haya placeholders, que el HTML esté escapado correctamente y que ambos PDFs Harvard mantengan **estrictamente 1 página**.

## Publicación automática (GitHub Pages)

Cada `git push` a `main` ejecuta `.github/workflows/deploy-pages.yml`, corre las pruebas, reconstruye `dist/` y publica en https://dargt.github.io/.
