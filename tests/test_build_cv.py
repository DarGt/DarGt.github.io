import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts.build_cv import DEFAULT_CV_JSON, build_all, render_harvard_html, render_web_html
from scripts.validate_cv import validate_cv_data


SAMPLE_CV = {
    "meta": {
        "lang": "es",
        "pdf_filename": "CV_Test_Harvard.pdf",
    },
    "basics": {
        "name": "Darwin Joseph Rincón Chacón",
        "title": "Ingeniero en Informática",
        "headline": "Desarrollador Backend Python & Django",
        "location": "San Cristóbal, Táchira, Venezuela",
        "phone": "+58 414-7191990",
        "email": "darwinrincon540@gmail.com",
        "github": "https://github.com/DarGt",
        "website": "https://dargt.github.io",
        "linkedin": "",
        "summary": "Ingeniero en Informática con enfoque en Python & Django <script>alert(1)</script>.",
    },
    "experience": [
        {
            "role": "Especialista de Operaciones E-Commerce",
            "company": "Agencia E-Commerce (Mercado España)",
            "location": "Remoto",
            "period": "Oct. 2023 – Dic. 2023",
            "highlights": [
                "Gestión operativa de tiendas en Amazon para empresas españolas.",
            ],
        }
    ],
    "projects": [
        {
            "name": "Sistema E-Commerce & API REST",
            "subtitle": "Proyecto Universitario",
            "period": "2025 – 2026",
            "repo_url": "https://github.com/DarGt/Proyecto-de-3er-a-o",
            "tech": ["Python", "Django", "DRF", "MySQL"],
            "summary": "Plataforma web e-commerce con API REST.",
            "highlights": [
                "Autenticación JWT y control de acceso basado en roles (RBAC).",
            ],
        }
    ],
    "education": [
        {
            "degree": "Ingeniería en Informática",
            "institution": "Universidad Politécnica Territorial Agroindustrial del Estado Táchira (UPTAIET)",
            "location": "San Cristóbal, Venezuela",
            "period": "2022 – 2026",
            "details": "Título obtenido en Ingeniería en Informática.",
        }
    ],
    "skills": [
        {"category": "Lenguajes", "items": ["Python", "JavaScript", "SQL"]},
        {"category": "Frameworks", "items": ["Django", "Django REST Framework"]},
    ],
    "languages": [
        {"name": "Español", "level": "Nativo"},
        {"name": "Inglés", "level": "Intermedio (B1)"},
    ],
}


class TestValidateCv(unittest.TestCase):
    def test_valid_cv_returns_no_errors(self):
        self.assertEqual(validate_cv_data(SAMPLE_CV), [])

    def test_missing_required_basic_field_reports_error(self):
        broken = json.loads(json.dumps(SAMPLE_CV))
        broken["basics"]["email"] = ""
        errors = validate_cv_data(broken)
        self.assertTrue(any("email" in err.lower() for err in errors))

    def test_rejects_placeholder_tbd_strings(self):
        broken = json.loads(json.dumps(SAMPLE_CV))
        broken["basics"]["summary"] = "TODO completar resumen"
        errors = validate_cv_data(broken)
        self.assertTrue(any("placeholder" in err.lower() or "todo" in err.lower() for err in errors))


class TestRenderAndBuild(unittest.TestCase):
    def test_harvard_html_contains_core_sections_escapes_html_and_omits_empty_linkedin(self):
        html_out = render_harvard_html(SAMPLE_CV)
        self.assertIn("Darwin Joseph Rincón Chacón", html_out)
        self.assertIn("Ingeniería en Informática", html_out)
        self.assertIn("Sistema E-Commerce &amp; API REST", html_out)
        self.assertNotIn("<script>alert(1)</script>", html_out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)
        self.assertNotIn("LinkedIn", html_out)

    def test_web_html_links_to_harvard_pdf_and_includes_projects(self):
        html_out = render_web_html(SAMPLE_CV)
        self.assertIn("CV_Test_Harvard.pdf", html_out)
        self.assertIn("https://github.com/DarGt/Proyecto-de-3er-a-o", html_out)
        self.assertNotIn("<script>alert(1)</script>", html_out)

    def test_build_all_generates_web_harvard_html_and_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cv_json = tmp_path / "cv.json"
            cv_json.write_text(json.dumps(SAMPLE_CV, ensure_ascii=False), encoding="utf-8")
            dist_dir = tmp_path / "dist"

            outputs = build_all(cv_json_path=cv_json, dist_dir=dist_dir, generate_pdf=True)

            self.assertTrue(outputs["web_html"].exists())
            self.assertTrue(outputs["harvard_html"].exists())
            self.assertTrue(outputs["pdf_path"].exists())
            self.assertGreater(outputs["pdf_path"].stat().st_size, 5_000)

    def test_real_cv_json_renders_as_strictly_one_page_harvard_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            outputs = build_all(
                cv_json_path=DEFAULT_CV_JSON,
                dist_dir=Path(tmp) / "dist",
                generate_pdf=True,
            )
            pdf_bytes = outputs["pdf_path"].read_bytes()
            page_count = len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))
            self.assertEqual(
                page_count,
                1,
                f"Expected strict 1-page Harvard PDF, got {page_count} pages.",
            )


if __name__ == "__main__":
    unittest.main()
