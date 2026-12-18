"""Microsoft Word (.docx) Günlük Pazar İstihbarat Raporu Üreticisi (Anayasa Bölüm 11)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from src.config import REPORTS_DIR, STORE_PROFILE


def _set_cell_shading(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def _add_hyperlink(paragraph, url: str, text: str, color_hex: str = "1155CC") -> None:
    """Word paragrafına gerçek tıklanabilir bağlantı (hyperlink) ekler."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")

    c = OxmlElement("w:color")
    c.set(qn("w:val"), color_hex)
    r_pr.append(c)

    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    r_pr.append(u)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "18")  # 9pt
    r_pr.append(sz)

    new_run.append(r_pr)
    t_elem = OxmlElement("w:t")
    t_elem.text = text
    new_run.append(t_elem)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _format_header_row(row, bg_hex: str = "1B365D") -> None:
    for cell in row.cells:
        _set_cell_shading(cell, bg_hex)
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def _fmt_usd(val: float | None) -> str:
    return f"${val:.2f}" if val is not None else "Veri bulunamadı"


def _fmt_int(val: int | None) -> str:
    return f"{val:,}" if val is not None else "Veri bulunamadı"


def generate_daily_word_report(payload: dict[str, Any], output_path: Path | None = None) -> Path:
    """
    Anayasa Bölüm 11'deki tüm zorunlu başlıkları (A - G) içeren
    profesyonel Word (.docx) raporunu `raporlar/` klasörüne yazar.
    """
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    run_date = payload["run_date"]
    if output_path is None:
        output_path = REPORTS_DIR / f"{run_date}_Gunluk_Etsy_Raporu.docx"

    doc = Document()

    # Sayfa kenar boşlukları (geniş tablolar için rahat okuma düzeni)
    for section in doc.sections:
        section.top_margin = Inches(0.65)
        section.bottom_margin = Inches(0.65)
        section.left_margin = Inches(0.6)
        section.right_margin = Inches(0.6)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)

    # ÜST BAŞLIK
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t_run = title_p.add_run("DAILY DIGITAL PRODUCT MARKET INTELLIGENCE REPORT")
    t_run.bold = True
    t_run.font.size = Pt(17)
    t_run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    s_run = sub_p.add_run("Günlük Dijital Ürün Pazar Araştırma ve Satılabilirlik İstihbarat Raporu")
    s_run.italic = True
    s_run.font.size = Pt(11.5)
    s_run.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)

    # KÜNYE TABLOSU
    meta_table = doc.add_table(rows=4, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_rows = [
        ("Rapor Tarihi & Dönemi", f"{run_date} (Üretim Zamanı UTC: {payload['generated_at_utc']})"),
        ("Veri Kaynağı", f"Resmî Etsy Open API v3 (App ID: {payload.get('application_id') or 'Doğrulandı'}) — Gerçek Canlı Veri"),
        ("Mağaza & Pazar Profili", f"Mağaza Konumu: {STORE_PROFILE['magaza_konumu']} | Satış Pazarı: {STORE_PROFILE['satis_pazari']}"),
        ("Odak Kategoriler", "Excel/Google Sheets, PDF Rehber/Planlayıcı, Hazır Prompt Paketleri, AI Skills & İş Şablonları"),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = meta_table.rows[idx].cells
        _set_cell_shading(c0, "EDF2F7")
        _set_cell_shading(c1, "F8FAFC")
        r0 = c0.paragraphs[0].add_run(k)
        r0.bold = True
        r0.font.size = Pt(9.5)
        r1 = c1.paragraphs[0].add_run(v)
        r1.font.size = Pt(9.5)

    note_p = doc.add_paragraph()
    note_run = note_p.add_run(
        "Veri Doğruluk İlkesi (Anayasa Madde 2.3): Bu rapordaki fiyat, favori sayısı, görüntülenme sayısı, etiketler ve mağaza "
        "toplam satış rakamları doğrudan resmî Etsy API v3 üzerinden alınmış gerçek verilerdir. Etsy API ürün bazlı tekil satış "
        "adedini herkese açık paylaşmadığından ('Veri bulunamadı'), satılabilirlik gücü; ürün favori toplama hızı (aylık favori ivmesi), "
        "görüntülenme ve mağaza toplam satışı üzerinden analitik olarak puanlanmıştır."
    )
    note_run.font.size = Pt(9)
    note_run.italic = True
    note_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # =========================================================================
    # A. GÜNÜN ÖZETİ
    # =========================================================================
    doc.add_heading("A. Günün Özeti", level=1)
    sum_bullets = [
        f"Taranan Platform: Etsy (Resmî Open API v3 — Kapsam dışı 3D/SVG/Sanat ilanları otomatik elendi)",
        f"İncelenen Odak Dijital Ürün Sayısı: {payload['scanned_total']} tekil aktif ilan",
        f"Veritabanına İlk Kez Giren Yeni Keşif Sayısı: {payload['new_discoveries_count']} ürün",
        f"Detaylı Mağaza Analizi Yapılan Satıcı Sayısı: {payload['shops_enriched_count']} mağaza",
    ]
    for b in sum_bullets:
        p = doc.add_paragraph(b, style="List Bullet")
        p.paragraph_format.space_after = Pt(2)

    cat_tbl = doc.add_table(rows=1, cols=7)
    cat_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers_a = [
        "Odak Kategori",
        "İncelenen",
        "Pazar Havuzu",
        "Medyan Fiyat",
        "Ort. Favori",
        "Fırsat Puanı",
        "Karar",
    ]
    for i, h in enumerate(headers_a):
        cat_tbl.rows[0].cells[i].paragraphs[0].add_run(h)
    _format_header_row(cat_tbl.rows[0])

    for cs in payload["category_summaries"]:
        row = cat_tbl.add_row()
        vals = [
            cs["name"],
            str(cs["scanned_count"]),
            f"{cs['market_pool_estimate']:,}",
            _fmt_usd(cs["price_stats"].get("median")),
            str(cs["avg_favorers"]),
            f"{cs['opportunity_score']}/100",
            cs["decision"],
        ]
        for i, val in enumerate(vals):
            r = row.cells[i].paragraphs[0].add_run(val)
            r.font.size = Pt(9)
            if i == 6:
                r.bold = True

    # =========================================================================
    # B. YENİ EKLENEN VE DİKKAT ÇEKEN ÜRÜNLER (SON 14 GÜN)
    # =========================================================================
    doc.add_heading("B. Yeni Eklenen ve Dikkat Çeken Dijital Ürünler (Son 14 Gün)", level=1)
    recent_list = payload.get("recent_listings") or []
    if not recent_list:
        doc.add_paragraph("Son 14 gün içinde listelenmiş ve kriterleri sağlayan yeni ürün verisi bulunamadı.")
    else:
        doc.add_paragraph(
            "Son 14 gün içinde Etsy'de yayına girmiş ve şimdiden görüntülenme veya favori sinyali almaya başlamış odak ürünler:"
        )
        new_tbl = doc.add_table(rows=1, cols=7)
        new_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        headers_b = ["Ürün Başlığı (Bağlantı)", "Kategori", "Mağaza (Toplam Satış)", "İlk Tarih", "Fiyat (USD)", "Favori", "Görüntülenme"]
        for i, h in enumerate(headers_b):
            new_tbl.rows[0].cells[i].paragraphs[0].add_run(h)
        _format_header_row(new_tbl.rows[0], bg_hex="2C5282")

        for item in recent_list[:12]:
            row = new_tbl.add_row()
            p_link = row.cells[0].paragraphs[0]
            short_title = item["title"][:68] + ("..." if len(item["title"]) > 68 else "")
            _add_hyperlink(p_link, item["url"], short_title)

            shop_label = item.get("shop_name") or f"Shop #{item.get('shop_id')}"
            if item.get("shop_sold_count") is not None:
                shop_label += f" ({item['shop_sold_count']:,} satış)"

            other_cols = [
                item["category_name"],
                shop_label,
                item.get("created_date_str") or "Veri bulunamadı",
                _fmt_usd(item.get("price_usd")),
                _fmt_int(item.get("num_favorers")),
                _fmt_int(item.get("views")),
            ]
            for idx, val in enumerate(other_cols, start=1):
                r = row.cells[idx].paragraphs[0].add_run(val)
                r.font.size = Pt(8.5)

    # =========================================================================
    # C. TREND VE POPÜLER ÜRÜNLER (SATILABİLİRLİK SİNYALİ EN YÜKSEKLER)
    # =========================================================================
    doc.add_heading("C. Trend ve Yüksek Talep Sinyali Veren Ürünler", level=1)
    doc.add_paragraph(
        "Toplam favori sayısı, aylık favori toplama ivmesi (Favori/30 Gün) ve görüntülenme verilerine göre en güçlü satılabilirlik sinyali veren ürünler:"
    )

    tr_tbl = doc.add_table(rows=1, cols=7)
    tr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers_c = [
        "Ürün Başlığı (Bağlantı)",
        "Kategori",
        "Mağaza (Mağaza Satışı)",
        "Fiyat (USD)",
        "Favori (Aylık Hız)",
        "Görüntülenme",
        "Talep Skoru",
    ]
    for i, h in enumerate(headers_c):
        tr_tbl.rows[0].cells[i].paragraphs[0].add_run(h)
    _format_header_row(tr_tbl.rows[0], bg_hex="1B365D")

    for item in payload["trending_listings"][:15]:
        row = tr_tbl.add_row()
        p_link = row.cells[0].paragraphs[0]
        short_title = item["title"][:68] + ("..." if len(item["title"]) > 68 else "")
        _add_hyperlink(p_link, item["url"], short_title)

        shop_label = item.get("shop_name") or f"Shop #{item.get('shop_id')}"
        if item.get("shop_sold_count") is not None:
            shop_label += f" ({item['shop_sold_count']:,})"

        fav_str = f"{_fmt_int(item.get('num_favorers'))} ({item.get('favs_per_30d', 0)}/ay)"
        cols_c = [
            item["category_name"],
            shop_label,
            _fmt_usd(item.get("price_usd")),
            fav_str,
            _fmt_int(item.get("views")),
            f"{item['demand_score']}/100",
        ]
        for idx, val in enumerate(cols_c, start=1):
            r = row.cells[idx].paragraphs[0].add_run(val)
            r.font.size = Pt(8.5)
            if idx == 6:
                r.bold = True

    # =========================================================================
    # D. RAKİP FİYAT ANALİZİ VE FİYAT KONUMLANDIRMA ÖNERİSİ (USD)
    # =========================================================================
    doc.add_heading("D. Rakip Fiyat Analizi ve Satış Fiyatı Önerileri (USD)", level=1)
    doc.add_paragraph(
        "Odak kategorilerdeki gerçek rakip ilan fiyatları üzerinden hesaplanan dağılım ve Türkiye merkezli global mağazamız için 3 kademeli USD fiyat önerisi:"
    )

    pr_tbl = doc.add_table(rows=1, cols=8)
    pr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers_d = [
        "Kategori",
        "En Düşük",
        "Medyan",
        "Ortalama",
        "En Yüksek",
        "Yaygın Aralık",
        "Giriş / Standart",
        "Premium Paket",
    ]
    for i, h in enumerate(headers_d):
        pr_tbl.rows[0].cells[i].paragraphs[0].add_run(h)
    _format_header_row(pr_tbl.rows[0], bg_hex="2D3748")

    for cs in payload["category_summaries"]:
        ps = cs["price_stats"]
        row = pr_tbl.add_row()
        econ_std = f"{_fmt_usd(ps.get('recommended_economy'))} / {_fmt_usd(ps.get('recommended_standard'))}"
        vals_d = [
            cs["name"],
            _fmt_usd(ps.get("min")),
            _fmt_usd(ps.get("median")),
            _fmt_usd(ps.get("mean")),
            _fmt_usd(ps.get("max")),
            str(ps.get("common_range")),
            econ_std,
            _fmt_usd(ps.get("recommended_premium")),
        ]
        for idx, val in enumerate(vals_d):
            r = row.cells[idx].paragraphs[0].add_run(val)
            r.font.size = Pt(8.5)

    # =========================================================================
    # E. YENİ TİCARİ FIRSATLAR VE 100 ÜZERİNDEN PUANLAMA (ANAYASA BÖLÜM 6.1 & 16)
    # =========================================================================
    doc.add_heading("E. Keşfedilen Ticari Ürün Fırsatları ve Puanlama", level=1)
    for rank, opp in enumerate(payload["opportunities"], start=1):
        h_p = doc.add_paragraph()
        h_run = h_p.add_run(
            f"{rank}. {opp['idea_title']}  —  [{opp['decision']} | {opp['total_score']}/100 Puan]"
        )
        h_run.bold = True
        h_run.font.size = Pt(11)
        h_run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

        p_rat = doc.add_paragraph()
        p_rat.paragraph_format.space_after = Pt(2)
        p_rat.add_run("Kategori & Veri Güveni: ").bold = True
        p_rat.add_run(f"{opp['category_name']} — {opp['confidence']} (Son 60 günde hızlı favori alan genç ilan sayısı: {opp.get('young_winners_count', 0)})\n")
        p_rat.add_run("Farklılaşma ve Satılabilirlik Gerekçesi: ").bold = True
        p_rat.add_run(opp["rationale"] + "\n")

        ps = opp["price_stats"]
        p_rat.add_run("Önerilen Satış Fiyatı Konumu (USD): ").bold = True
        p_rat.add_run(
            f"Pazara Giriş: {_fmt_usd(ps.get('recommended_economy'))} | "
            f"Standart: {_fmt_usd(ps.get('recommended_standard'))} | "
            f"Premium Bundle: {_fmt_usd(ps.get('recommended_premium'))}\n"
        )

        if opp.get("breakdown"):
            bd_str = " | ".join(f"{k}: {v}" for k, v in opp["breakdown"].items())
            p_rat.add_run("Puan Kırılımı: ").bold = True
            r_bd = p_rat.add_run(bd_str)
            r_bd.font.size = Pt(9)
            r_bd.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)

    # =========================================================================
    # F. ETSY SEO VE GERÇEK RAKİP ETİKET (TAG) FIRSATLARI
    # =========================================================================
    doc.add_heading("F. Etsy SEO ve Yüksek Talep Gören Rakip Etiketleri (Tags)", level=1)
    doc.add_paragraph(
        "Her odak kategoride en yüksek talep skoruna sahip gerçek rakip ilanların kullandığı en güçlü Etsy etiketleri (13 etiket stratejisi için doğrudan referans):"
    )
    for cat_name, tags in payload["seo_tag_clusters"].items():
        p_seo = doc.add_paragraph()
        p_seo.paragraph_format.space_after = Pt(4)
        r_cat = p_seo.add_run(f"• {cat_name}: ")
        r_cat.bold = True
        if tags:
            tag_text = ", ".join(f"{t} ({cnt})" for t, cnt in tags[:13])
        else:
            tag_text = "Veri bulunamadı"
        p_seo.add_run(tag_text)

    # =========================================================================
    # G. ÖNERİLEN AKSİYONLAR (İLK 3 ÖNCELİKLİ ADIM)
    # =========================================================================
    doc.add_heading("G. Önerilen Aksiyonlar (İncelenmeye Değer İlk 3 Fırsat)", level=1)
    top3 = payload["opportunities"][:3]
    for idx, opp in enumerate(top3, start=1):
        ps = opp["price_stats"]
        tags_preview = ", ".join(opp.get("top_tags", [])[:6]) or "Veri bulunamadı"
        act_p = doc.add_paragraph(style="List Number")
        r_b = act_p.add_run(f"{opp['idea_title']} ({opp['decision']} — {opp['total_score']}/100): ")
        r_b.bold = True
        act_p.add_run(
            f"Hedef fiyat aralığı {_fmt_usd(ps.get('recommended_standard'))} – {_fmt_usd(ps.get('recommended_premium'))}. "
            f"Öncelikli SEO etiketleri: [{tags_preview}]. "
            f"Bir sonraki adımda bu alt nişteki en güçlü 10 rakibin olumsuz müşteri yorumları taranarak ürün paketi tasarlanmalıdır."
        )

    footer_p = doc.add_paragraph()
    footer_p.paragraph_format.space_before = Pt(12)
    f_run = footer_p.add_run(
        "Not (Anayasa Bölüm 16): Bu rapor karar destek amaçlıdır; sistem kullanıcı onayı olmadan ürün seçmez veya Etsy'de ilan yayınlamaz."
    )
    f_run.italic = True
    f_run.font.size = Pt(8.5)
    f_run.font.color.rgb = RGBColor(0x71, 0x80, 0x96)

    doc.save(output_path)
    return output_path
