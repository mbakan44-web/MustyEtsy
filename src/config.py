"""Proje yapılandırması ve Anayasa (Bölüm 2.1 & 3.1) kategori sınırları."""

from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "raporlar"
DB_PATH = DATA_DIR / "etsy_istihbarat.db"

ETSY_API_BASE = "https://api.etsy.com/v3/application"
ETSY_KEYSTRING = os.getenv("ETSY_KEYSTRING", "").strip()
ETSY_SHARED_SECRET = os.getenv("ETSY_SHARED_SECRET", "").strip()

STORE_PROFILE = {
    "magaza_konumu": "Türkiye",
    "satis_pazari": "Global (ABD, İngiltere, Kanada, Avustralya, Avrupa - İngilizce / USD)",
    "odak": "Satılabilirlik ve Talep Gücü",
}

# Anayasa Bölüm 2.1 ve 3.1: Kesin Odak Kategorileri
TARGET_CATEGORIES = [
    {
        "slug": "excel_sheets",
        "name": "Excel & Google Sheets Şablonları",
        "queries": [
            "excel template dashboard",
            "google sheets budget tracker",
            "business spreadsheet template",
            "small business bookkeeping excel",
        ],
    },
    {
        "slug": "pdf_guides_workbooks",
        "name": "PDF Rehberler, E-Kitaplar & Çalışma Kitapları",
        "queries": [
            "digital pdf guide workbook",
            "small business ebook guide",
            "printable checklist planner pdf",
            "digital planner tracker pdf",
        ],
    },
    {
        "slug": "prompt_packs",
        "name": "Hazır Prompt Paketleri (Prompt Packs)",
        "queries": [
            "chatgpt prompt pack",
            "ai prompts bundle business",
            "claude chatgpt prompts",
            "midjourney ai prompt guide",
        ],
    },
    {
        "slug": "ai_skills_agents",
        "name": "AI Skills, AI Agents & Otomasyon Şablonları",
        "queries": [
            "ai agent template automation",
            "custom gpt prompt system",
            "n8n make automation template",
            "ai workflow business guide",
        ],
    },
    {
        "slug": "business_notion_templates",
        "name": "İş, Notion, Word & Sunum Şablonları",
        "queries": [
            "notion business template",
            "sop business template bundle",
            "client onboarding template",
            "project management template",
        ],
    },
]

# Anayasa Bölüm 2.1: Kesin Kapsam Dışı Tutulacak Kelimeler (3D, SVG, Hobi/Sanat gürültüsünü engeller)
EXCLUDED_KEYWORDS = {
    "stl",
    "3d print",
    "3d model",
    "cricut",
    "silhouette cameo",
    "laser cut",
    "glowforge",
    "embroidery",
    "cross stitch",
    "crochet pattern",
    "knitting pattern",
    "sewing pattern",
    "clipart",
    "wall art",
    "tumbler wrap",
    "sublimation",
    "svg cut file",
}
