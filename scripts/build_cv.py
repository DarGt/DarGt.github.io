"""Single-source-of-truth bilingual (ES/EN) builder for Darwin Rincón's Web CV and Harvard ATS PDFs."""

from html import escape
import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any, Mapping

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.validate_cv import validate_cv_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CV_JSON = PROJECT_ROOT / "data" / "cv.json"
DEFAULT_CV_EN_JSON = PROJECT_ROOT / "data" / "cv.en.json"
DEFAULT_DIST_DIR = PROJECT_ROOT / "dist"
TEMPLATES_DIR = PROJECT_ROOT / "templates"

I18N: dict[str, dict[str, str]] = {
    "es": {
        "back_web": "← Volver al CV Web",
        "web_index_href": "index.html",
        "harvard_href": "harvard.html",
        "alt_web_href": "en.html",
        "alt_harvard_href": "harvard-en.html",
        "alt_pdf_filename": "CV_Darwin_Rincon_Harvard_EN.pdf",
        "switch_lang": "English version",
        "switch_short": "EN",
        "download_pdf": "Descargar PDF",
        "print": "Imprimir",
        "summary": "Perfil Profesional",
        "experience": "Experiencia Profesional",
        "projects": "Proyectos Destacados",
        "education": "Formación Académica",
        "skills": "Habilidades Técnicas e Idiomas",
        "tech": "Tecnologías:",
        "languages": "Idiomas",
        "nav_projects": "Proyectos",
        "nav_experience": "Experiencia",
        "nav_education": "Educación",
        "nav_skills": "Stack",
        "toggle_theme": "Cambiar tema",
        "theme_light": "Claro",
        "theme_dark": "Oscuro",
        "top_pdf": "CV Harvard (PDF)",
        "cta_pdf": "Descargar CV Harvard (ES)",
        "cta_harvard": "Ver versión Harvard",
        "cta_alt_pdf": "Resume PDF (EN)",
        "copy_email": "Copiar correo",
        "copied_prefix": "Correo copiado: ",
        "kicker_projects": "Ingeniería aplicada",
        "kicker_experience": "Entorno comercial",
        "kicker_education": "Título universitario",
        "kicker_skills": "Herramientas",
        "sec_skills": "Stack Técnico e Idiomas",
        "footer_harvard": "Versión Harvard",
        "repo_cta": "Ver repositorio en GitHub ↗",
    },
    "en": {
        "back_web": "← Back to Web CV",
        "web_index_href": "en.html",
        "harvard_href": "harvard-en.html",
        "alt_web_href": "index.html",
        "alt_harvard_href": "harvard.html",
        "alt_pdf_filename": "CV_Darwin_Rincon_Harvard.pdf",
        "switch_lang": "Versión en Español",
        "switch_short": "ES",
        "download_pdf": "Download PDF",
        "print": "Print",
        "summary": "Professional Summary",
        "experience": "Experience",
        "projects": "Featured Projects",
        "education": "Education",
        "skills": "Technical Skills & Languages",
        "tech": "Technologies:",
        "languages": "Languages",
        "nav_projects": "Projects",
        "nav_experience": "Experience",
        "nav_education": "Education",
        "nav_skills": "Stack",
        "toggle_theme": "Toggle theme",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "top_pdf": "Harvard PDF",
        "cta_pdf": "Download Harvard Resume (EN)",
        "cta_harvard": "View Harvard layout",
        "cta_alt_pdf": "CV PDF (ES)",
        "copy_email": "Copy email",
        "copied_prefix": "Email copied: ",
        "kicker_projects": "Applied engineering",
        "kicker_experience": "Commercial experience",
        "kicker_education": "University degree",
        "kicker_skills": "Core toolkit",
        "sec_skills": "Technical Stack & Languages",
        "footer_harvard": "Harvard layout",
        "repo_cta": "View repository on GitHub ↗",
    },
}


def _esc(value: Any) -> str:
    return escape(str(value or ""), quote=True)


def _labels_for(data: Mapping[str, Any]) -> dict[str, str]:
    lang = str(data.get("meta", {}).get("lang", "es")).lower()
    return I18N.get(lang, I18N["es"])


def _render_harvard_contact(basics: Mapping[str, Any]) -> str:
    parts: list[str] = [
        _esc(basics["location"]),
        f'<a href="tel:{_esc(basics.get("phone_href") or basics["phone"])}">{_esc(basics["phone"])}</a>',
        f'<a href="mailto:{_esc(basics["email"])}">{_esc(basics["email"])}</a>',
        f'<a href="{_esc(basics["github"])}">{_esc(basics.get("github_label") or basics["github"])}</a>',
    ]
    if str(basics.get("website", "")).strip():
        parts.append(
            f'<a href="{_esc(basics["website"])}">{_esc(basics.get("website_label") or basics["website"])}</a>'
        )
    if str(basics.get("linkedin", "")).strip():
        parts.append(
            f'<a href="{_esc(basics["linkedin"])}">{_esc(basics.get("linkedin_label") or "LinkedIn")}</a>'
        )
    return '<span class="sep">|</span>'.join(parts)


def render_harvard_html(data: Mapping[str, Any]) -> str:
    template = (TEMPLATES_DIR / "harvard.html").read_text(encoding="utf-8")
    meta = data.get("meta", {})
    basics = data["basics"]
    lbl = _labels_for(data)

    exp_blocks: list[str] = []
    for item in data.get("experience", []):
        bullets = "".join(f"<li>{_esc(b)}</li>" for b in item.get("highlights", []))
        exp_blocks.append(
            f"""
            <article class="entry">
              <div class="entry-header">
                <span class="entry-title">{_esc(item["role"])}</span>
                <span class="entry-period">{_esc(item["period"])}</span>
              </div>
              <div class="entry-sub">
                <span>{_esc(item["company"])}</span>
                <span>{_esc(item.get("location", ""))}</span>
              </div>
              <ul class="bullets">{bullets}</ul>
            </article>
            """
        )

    proj_blocks: list[str] = []
    for proj in data.get("projects", []):
        bullets = "".join(f"<li>{_esc(b)}</li>" for b in proj.get("highlights", []))
        tech_csv = ", ".join(_esc(t) for t in proj.get("tech", []))
        repo_url = str(proj.get("repo_url", "")).strip()
        repo_label = str(proj.get("repo_label") or repo_url).strip()
        title_html = (
            f'<a href="{_esc(repo_url)}">{_esc(proj["name"])}</a>'
            if repo_url
            else _esc(proj["name"])
        )
        repo_right = f'<a href="{_esc(repo_url)}">{_esc(repo_label)}</a>' if repo_url else ""
        proj_blocks.append(
            f"""
            <article class="entry">
              <div class="entry-header">
                <span class="entry-title">{title_html}</span>
                <span class="entry-period">{_esc(proj["period"])}</span>
              </div>
              <div class="entry-sub">
                <span>{_esc(proj.get("subtitle", ""))}</span>
                <span>{repo_right}</span>
              </div>
              <div class="entry-tech"><strong>{_esc(lbl["tech"])}</strong> {tech_csv}</div>
              <ul class="bullets">{bullets}</ul>
            </article>
            """
        )

    edu_blocks: list[str] = []
    for edu in data.get("education", []):
        details = str(edu.get("details", "")).strip()
        details_html = f'<ul class="bullets"><li>{_esc(details)}</li></ul>' if details else ""
        edu_blocks.append(
            f"""
            <article class="entry">
              <div class="entry-header">
                <span class="entry-title">{_esc(edu["degree"])}</span>
                <span class="entry-period">{_esc(edu["period"])}</span>
              </div>
              <div class="entry-sub">
                <span>{_esc(edu["institution"])}</span>
                <span>{_esc(edu.get("location", ""))}</span>
              </div>
              {details_html}
            </article>
            """
        )

    skills_rows = [
        f'<li><strong>{_esc(cat["category"])}:</strong> {", ".join(_esc(i) for i in cat.get("items", []))}</li>'
        for cat in data.get("skills", [])
    ]
    lang_str = ", ".join(
        f'{_esc(l["name"])} ({_esc(l["level"])})' for l in data.get("languages", [])
    )
    languages_html = (
        f'<li><strong>{_esc(lbl["languages"])}:</strong> {lang_str}</li>' if lang_str else ""
    )

    replacements = {
        "{{LANG}}": _esc(meta.get("lang", "es")),
        "{{NAME}}": _esc(basics["name"]),
        "{{TITLE}}": _esc(basics["title"]),
        "{{HEADLINE}}": _esc(basics.get("headline", "")),
        "{{CONTACT_HTML}}": _render_harvard_contact(basics),
        "{{SUMMARY}}": _esc(basics["summary"]),
        "{{EXPERIENCE_HTML}}": "\n".join(exp_blocks),
        "{{PROJECTS_HTML}}": "\n".join(proj_blocks),
        "{{EDUCATION_HTML}}": "\n".join(edu_blocks),
        "{{SKILLS_HTML}}": "\n".join(skills_rows),
        "{{LANGUAGES_HTML}}": languages_html,
        "{{PDF_FILENAME}}": _esc(meta.get("pdf_filename", "CV_Darwin_Rincon_Harvard.pdf")),
        "{{WEB_INDEX_HREF}}": _esc(lbl["web_index_href"]),
        "{{ALT_HARVARD_HREF}}": _esc(lbl["alt_harvard_href"]),
        "{{LBL_BACK_WEB}}": _esc(lbl["back_web"]),
        "{{LBL_SWITCH_LANG}}": _esc(lbl["switch_lang"]),
        "{{LBL_DOWNLOAD_PDF}}": _esc(lbl["download_pdf"]),
        "{{LBL_PRINT}}": _esc(lbl["print"]),
        "{{LBL_SUMMARY}}": _esc(lbl["summary"]),
        "{{LBL_EXPERIENCE}}": _esc(lbl["experience"]),
        "{{LBL_PROJECTS}}": _esc(lbl["projects"]),
        "{{LBL_EDUCATION}}": _esc(lbl["education"]),
        "{{LBL_SKILLS}}": _esc(lbl["skills"]),
    }
    output = template
    for key, val in replacements.items():
        output = output.replace(key, val)
    return output


def render_web_html(data: Mapping[str, Any]) -> str:
    template = (TEMPLATES_DIR / "web.html").read_text(encoding="utf-8")
    meta = data.get("meta", {})
    basics = data["basics"]
    lbl = _labels_for(data)

    linkedin_url = str(basics.get("linkedin", "")).strip()
    linkedin_btn = (
        f'<a class="btn btn-ghost" href="{_esc(linkedin_url)}" target="_blank" rel="noopener noreferrer">LinkedIn</a>'
        if linkedin_url
        else ""
    )

    proj_cards: list[str] = []
    for proj in data.get("projects", []):
        bullets = "".join(f"<li>{_esc(b)}</li>" for b in proj.get("highlights", []))
        tags = "".join(f'<span class="tag">{_esc(t)}</span>' for t in proj.get("tech", []))
        repo_url = str(proj.get("repo_url", "")).strip()
        links_html = (
            f'<div class="card-links"><a href="{_esc(repo_url)}" target="_blank" rel="noopener noreferrer">{_esc(lbl["repo_cta"])}</a></div>'
            if repo_url
            else ""
        )
        proj_cards.append(
            f"""
            <article class="card">
              <div class="card-top">
                <h3 class="card-title">{_esc(proj["name"])}</h3>
                <span class="card-period">{_esc(proj["period"])}</span>
              </div>
              <p class="card-subtitle">{_esc(proj.get("subtitle", ""))}</p>
              <p class="card-summary">{_esc(proj.get("summary", ""))}</p>
              <ul class="card-list">{bullets}</ul>
              <div class="tags">{tags}</div>
              {links_html}
            </article>
            """
        )

    exp_cards: list[str] = []
    for item in data.get("experience", []):
        bullets = "".join(f"<li>{_esc(b)}</li>" for b in item.get("highlights", []))
        exp_cards.append(
            f"""
            <article class="card">
              <div class="card-top">
                <h3 class="card-title">{_esc(item["role"])}</h3>
                <span class="card-period">{_esc(item["period"])}</span>
              </div>
              <p class="card-subtitle">{_esc(item["company"])} · {_esc(item.get("location", ""))}</p>
              <ul class="card-list">{bullets}</ul>
            </article>
            """
        )

    edu_cards: list[str] = []
    for edu in data.get("education", []):
        details = str(edu.get("details", "")).strip()
        details_p = (
            f'<p class="card-summary" style="margin-bottom:0;">{_esc(details)}</p>' if details else ""
        )
        edu_cards.append(
            f"""
            <article class="card">
              <div class="card-top">
                <h3 class="card-title">{_esc(edu["degree"])}</h3>
                <span class="card-period">{_esc(edu["period"])}</span>
              </div>
              <p class="card-subtitle">{_esc(edu["institution"])} · {_esc(edu.get("location", ""))}</p>
              {details_p}
            </article>
            """
        )

    skill_boxes: list[str] = []
    for cat in data.get("skills", []):
        tags = "".join(f'<span class="tag">{_esc(i)}</span>' for i in cat.get("items", []))
        skill_boxes.append(
            f"""
            <div class="skill-box">
              <h3>{_esc(cat["category"])}</h3>
              <div class="tags" style="margin-bottom:0;">{tags}</div>
            </div>
            """
        )

    lang_tags = "".join(
        f'<span class="tag">{_esc(l["name"])}: {_esc(l["level"])}</span>'
        for l in data.get("languages", [])
    )
    languages_box = (
        f"""
        <div class="skill-box">
          <h3>{_esc(lbl["languages"])}</h3>
          <div class="tags" style="margin-bottom:0;">{lang_tags}</div>
        </div>
        """
        if lang_tags
        else ""
    )

    replacements = {
        "{{LANG}}": _esc(meta.get("lang", "es")),
        "{{PAGE_TITLE}}": _esc(meta.get("page_title") or f'{basics["name"]} — {basics["title"]}'),
        "{{META_DESCRIPTION}}": _esc(meta.get("meta_description") or basics["summary"]),
        "{{SHORT_NAME}}": _esc(basics.get("short_name") or basics["name"]),
        "{{NAME}}": _esc(basics["name"]),
        "{{TITLE}}": _esc(basics["title"]),
        "{{HEADLINE}}": _esc(basics.get("headline", "")),
        "{{AVAILABILITY}}": _esc(basics.get("availability", "")),
        "{{SUMMARY}}": _esc(basics["summary"]),
        "{{LOCATION}}": _esc(basics["location"]),
        "{{EMAIL}}": _esc(basics["email"]),
        "{{PHONE}}": _esc(basics["phone"]),
        "{{PHONE_HREF}}": _esc(basics.get("phone_href") or basics["phone"]),
        "{{GITHUB_URL}}": _esc(basics["github"]),
        "{{GITHUB_LABEL}}": _esc(basics.get("github_label") or basics["github"]),
        "{{PDF_FILENAME}}": _esc(meta.get("pdf_filename", "CV_Darwin_Rincon_Harvard.pdf")),
        "{{ALT_PDF_FILENAME}}": _esc(lbl["alt_pdf_filename"]),
        "{{HARVARD_HREF}}": _esc(lbl["harvard_href"]),
        "{{ALT_WEB_HREF}}": _esc(lbl["alt_web_href"]),
        "{{LBL_SWITCH_LANG}}": _esc(lbl["switch_lang"]),
        "{{LBL_SWITCH_SHORT}}": _esc(lbl["switch_short"]),
        "{{NAV_PROJECTS}}": _esc(lbl["nav_projects"]),
        "{{NAV_EXPERIENCE}}": _esc(lbl["nav_experience"]),
        "{{NAV_EDUCATION}}": _esc(lbl["nav_education"]),
        "{{NAV_SKILLS}}": _esc(lbl["nav_skills"]),
        "{{LBL_TOGGLE_THEME}}": _esc(lbl["toggle_theme"]),
        "{{LBL_THEME_LIGHT}}": _esc(lbl["theme_light"]),
        "{{LBL_THEME_DARK}}": _esc(lbl["theme_dark"]),
        "{{LBL_TOP_PDF}}": _esc(lbl["top_pdf"]),
        "{{LBL_CTA_PDF}}": _esc(lbl["cta_pdf"]),
        "{{LBL_CTA_HARVARD}}": _esc(lbl["cta_harvard"]),
        "{{LBL_CTA_ALT_PDF}}": _esc(lbl["cta_alt_pdf"]),
        "{{LBL_COPY_EMAIL}}": _esc(lbl["copy_email"]),
        "{{LBL_COPIED_PREFIX}}": _esc(lbl["copied_prefix"]),
        "{{SEC_PROJECTS}}": _esc(lbl["projects"]),
        "{{SEC_EXPERIENCE}}": _esc(lbl["experience"]),
        "{{SEC_EDUCATION}}": _esc(lbl["education"]),
        "{{SEC_SKILLS}}": _esc(lbl["sec_skills"]),
        "{{KICKER_PROJECTS}}": _esc(lbl["kicker_projects"]),
        "{{KICKER_EXPERIENCE}}": _esc(lbl["kicker_experience"]),
        "{{KICKER_EDUCATION}}": _esc(lbl["kicker_education"]),
        "{{KICKER_SKILLS}}": _esc(lbl["kicker_skills"]),
        "{{LBL_FOOTER_HARVARD}}": _esc(lbl["footer_harvard"]),
        "{{LINKEDIN_BTN_HTML}}": linkedin_btn,
        "{{WEB_PROJECTS_HTML}}": "\n".join(proj_cards),
        "{{WEB_EXPERIENCE_HTML}}": "\n".join(exp_cards),
        "{{WEB_EDUCATION_HTML}}": "\n".join(edu_cards),
        "{{WEB_SKILLS_HTML}}": "\n".join(skill_boxes),
        "{{WEB_LANGUAGES_HTML}}": languages_box,
    }
    output = template
    for key, val in replacements.items():
        output = output.replace(key, val)
    return output


def find_headless_browser() -> str | None:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "msedge",
        "google-chrome",
        "chromium",
        "chromium-browser",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.is_absolute() and path.exists():
            return str(path)
        found = shutil.which(candidate)
        if found:
            return found
    return None


def compile_html_to_pdf(html_path: Path, pdf_path: Path) -> Path:
    browser = find_headless_browser()
    if not browser:
        raise RuntimeError(
            "No se encontró Edge/Chrome/Chromium para generar el PDF automáticamente."
        )

    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        html_path.resolve().as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(
            f"Error al generar PDF ({result.returncode}): {result.stderr.strip()}"
        )
    return pdf_path


def build_all(
    cv_json_path: Path = DEFAULT_CV_JSON,
    dist_dir: Path = DEFAULT_DIST_DIR,
    generate_pdf: bool = True,
    web_filename: str = "index.html",
    harvard_filename: str = "harvard.html",
) -> dict[str, Path]:
    data = json.loads(cv_json_path.read_text(encoding="utf-8"))
    errors = validate_cv_data(data)
    if errors:
        raise ValueError(f"Errores en {cv_json_path.name}:\n- " + "\n- ".join(errors))

    dist_dir.mkdir(parents=True, exist_ok=True)
    web_html_path = dist_dir / web_filename
    harvard_html_path = dist_dir / harvard_filename
    pdf_filename = data.get("meta", {}).get("pdf_filename", "CV_Darwin_Rincon_Harvard.pdf")
    pdf_path = dist_dir / pdf_filename

    web_html_path.write_text(render_web_html(data), encoding="utf-8")
    harvard_html_path.write_text(render_harvard_html(data), encoding="utf-8")

    outputs = {
        "web_html": web_html_path,
        "harvard_html": harvard_html_path,
        "pdf_path": pdf_path,
    }
    if generate_pdf:
        compile_html_to_pdf(harvard_html_path, pdf_path)

    return outputs


def build_bilingual_site(
    es_json: Path = DEFAULT_CV_JSON,
    en_json: Path = DEFAULT_CV_EN_JSON,
    dist_dir: Path = DEFAULT_DIST_DIR,
    generate_pdf: bool = True,
) -> dict[str, Path]:
    es_out = build_all(
        cv_json_path=es_json,
        dist_dir=dist_dir,
        generate_pdf=generate_pdf,
        web_filename="index.html",
        harvard_filename="harvard.html",
    )
    en_out = build_all(
        cv_json_path=en_json,
        dist_dir=dist_dir,
        generate_pdf=generate_pdf,
        web_filename="en.html",
        harvard_filename="harvard-en.html",
    )
    return {
        "es_web": es_out["web_html"],
        "es_harvard": es_out["harvard_html"],
        "es_pdf": es_out["pdf_path"],
        "en_web": en_out["web_html"],
        "en_harvard": en_out["harvard_html"],
        "en_pdf": en_out["pdf_path"],
    }


if __name__ == "__main__":
    generated = build_bilingual_site()
    for label, path in generated.items():
        print(f"[OK] {label}: {path}")
