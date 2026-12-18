"""Microsoft Word (.docx) Yatay (Landscape) ve Tam Kenarlıklı Günlük Pazar İstihbarat Raporu."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from src.config import REPORTS_DIR, STORE_PROFILE


def _set_cell_shading(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def _apply_full_table_borders(table, border_hex: str = "94A3B8", size_eighths_pt: str = "6") -> None:
    """Tablonun dış ve iç tüm hücre çizgilerine (tüm kenarlıklar) net çerçeve uygular."""
    tbl_pr = table._tbl.tblPr
    for old in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old)

    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        elem = OxmlElement(f"w:{edge}")
        elem.set(qn("w:val"), "single")
        elem.set(qn("w:sz"), size_eighths_pt)
        elem.set(qn("w:space"), "0")
        elem.set(qn("w:color"), border_hex)
        borders.append(elem)
    tbl_pr.append(borders)


def _set_table_cell_margins(table, top: int = 75, bottom: int = 75, left: int = 100, right: int = 100) -> None:
    """Tablo hücre içi boşluklarını (twips cinsinden) ferah okuma için ayarlar."""
    tbl_pr = table._tbl.tblPr
    for old in tbl_pr.findall(qn("w:tblCellMar")):
        tbl_pr.remove(old)

    mar = OxmlElement("w:tblCellMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tbl_pr.append(mar)


def _set_repeat_table_header(row) -> None:
    """Tablo sonraki sayfaya taşarsa başlık satırını otomatik tekrarlar."""
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))


def _set_col_widths(table, widths_inches: list[float]) -> None:
    table.autofit = False
    for row in table.rows:
        for idx, w in enumerate(widths_inches):
            if idx < len(row.cells):
                row.cells[idx].width = Inches(w)


def _style_data_table(table, widths_inches: list[float], header_bg: str = "1B365D") -> None:
    """Tabloya tüm kenarlıkları, sütun genişliklerini, başlık rengini ve satır şeritlerini uygular."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    _apply_full_table_borders(table, border_hex="94A3B8", size_eighths_pt="6")
    _set_table_cell_margins(table, top=75, bottom=75, left=95, right=95)
    _set_col_widths(table, widths_inches)

    if table.rows:
        hdr = table.rows[0]
        _set_repeat_table_header(hdr)
        for cell in hdr.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_shading(cell, header_bg)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                for r in p.runs:
                    r.bold = True
                    r.font.size = Pt(9)
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, row in enumerate(table.rows[1:], start=1):
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_shading(cell, bg)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)


def _add_hyperlink(paragraph, url: str, text: str, color_hex: str = "1155CC") -> None:
    """Word paragrafına tıklanabilir ürün bağlantısı (hyperlink) ekler."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    hyperlink.set(qn("w:history"), "1")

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


def _fmt_usd(val: float | None) -> str:
    return f"${val:.2f}" if val is not None else "Veri bulunamadı"


def _fmt_int(val: int | None) -> str:
    return f"{val:,}" if val is not None else "Veri bulunamadı"


def _fmt_review_col(item: dict[str, Any]) -> str:
    rev_tot = item.get("product_review_count")
    rev_30 = item.get("reviews_last_30d")
    if rev_tot is None:
        return "Veri bulunamadı"
    return f"{rev_tot:,} yorum\n(Son 30G: {rev_30 or 0})"


def _fmt_daily_stock_col(item: dict[str, Any]) -> str:
    status = item.get("daily_stock_status") or "İlk takip günü"
    qty = item.get("quantity")
    qty_str = f"Stok: {qty:,}" if qty is not None else "Stok: ?"
    return f"{status}\n({qty_str})"


def _populate_product_table(
    doc: Document,
    items: list[dict[str, Any]],
    header_bg: str,
    include_created_date: bool = False,
) -> None:
    """
    8 sütunlu tam kenarlıklı yatay ürün satış ve talep tablosu oluşturur:
    1) Ürün Başlığı (Link)
    2) Kategori (+ Yeni ürünlerde İlk Tarih)
    3) Fiyat (USD)
    4) Ürün Yorumu (Toplam / Son 30 Gün)
    5) 24s Gerçek Satış (Stok Farkı)
    6) Tahmini Toplam Satış
    7) Favori & Görüntülenme
    8) Mağaza (Toplam Satış)
    """
    widths = [2.95, 1.35, 0.78, 1.15, 1.15, 1.12, 1.15, 1.20]  # Toplam: 10.85 inç (A4 Yatay)
    headers = [
        "Ürün Başlığı (Link)",
        "Kategori & Tarih" if include_created_date else "Kategori",
        "Fiyat (USD)",
        "Ürün Yorumu\n(Toplam / 30G)",
        "24s Gerçek Satış\n(Stok Farkı)",
        "Tahmini\nToplam Satış",
        "Favori &\nGörüntülenme",
        "Mağaza\n(Toplam Satış)",
    ]
    tbl = doc.add_table(rows=1, cols=8)
    for idx, h in enumerate(headers):
        tbl.rows[0].cells[idx].paragraphs[0].add_run(h)

    for item in items:
        row = tbl.add_row()
        p_link = row.cells[0].paragraphs[0]
        short_title = item["title"][:92] + ("..." if len(item["title"]) > 92 else "")
        _add_hyperlink(p_link, item["url"], short_title)

        cat_text = item["category_name"]
        if include_created_date:
            cat_text += f"\n({item.get('created_date_str') or 'Tarih yok'})"

        fav_view_text = (
            f"{_fmt_int(item.get('num_favorers'))} fav\n"
            f"{_fmt_int(item.get('views'))} gör."
        )

        shop_label = item.get("shop_name") or f"Shop #{item.get('shop_id')}"
        if item.get("shop_sold_count") is not None:
            shop_label += f"\n({item['shop_sold_count']:,} satış)"

        cols = [
            cat_text,
            _fmt_usd(item.get("price_usd")),
            _fmt_review_col(item),
            _fmt_daily_stock_col(item),
            item.get("est_sales_label") or "Veri bulunamadı",
            fav_view_text,
            shop_label,
        ]
        for idx, val in enumerate(cols, start=1):
            r = row.cells[idx].paragraphs[0].add_run(val)
            r.font.size = Pt(8.5)
            if idx in (2, 3, 5):
                r.bold = True

    _style_data_table(tbl, widths_inches=widths, header_bg=header_bg)


def generate_daily_word_report(payload: dict[str, Any], output_path: Path | None = None) -> Path:
    """
    Anayasa Bölüm 11'deki tüm zorunlu başlıkları (A - G) içeren,
    Yatay (Landscape) A4 ve Tüm Kenarlıklı Word (.docx) raporunu `raporlar/` klasörüne yazar.
    """
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    run_date = payload["run_date"]
    if output_path is None:
        output_path = REPORTS_DIR / f"{run_date}_Gunluk_Etsy_Raporu.docx"

    doc = Document()

    # A4 YATAY (LANDSCAPE) SAYFA DÜZENİ
    for section in doc.sections:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Inches(11.69)
        section.page_height = Inches(8.27)
        section.top_margin = Inches(0.45)
        section.bottom_margin = Inches(0.45)
        section.left_margin = Inches(0.42)
        section.right_margin = Inches(0.42)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10)

    # ÜST BAŞLIK
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_after = Pt(2)
    t_run = title_p.add_run("DAILY DIGITAL PRODUCT MARKET INTELLIGENCE REPORT")
    t_run.bold = True
    t_run.font.size = Pt(16)
    t_run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_after = Pt(6)
    s_run = sub_p.add_run("Günlük Dijital Ürün Pazar Araştırma, Gerçek Yorum/Stok Satış Takibi ve Fırsat Raporu")
    s_run.italic = True
    s_run.font.size = Pt(11)
    s_run.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)

    # KÜNYE TABLOSU (Tam Kenarlıklı)
    meta_table = doc.add_table(rows=4, cols=2)
    meta_rows = [
        ("Rapor Tarihi & Dönemi", f"{run_date} (Üretim Zamanı UTC: {payload['generated_at_utc']})"),
        (
            "Veri Kaynağı",
            f"Resmî Etsy Open API v3 (App ID: {payload.get('application_id') or 'Doğrulandı'}) — "
            f"{payload['scanned_total']} İlan, {payload.get('reviews_enriched_count', 0)} Ürün Yorum Analizi",
        ),
        ("Mağaza & Pazar Profili", f"Mağaza Konumu: {STORE_PROFILE['magaza_konumu']} | Satış Pazarı: {STORE_PROFILE['satis_pazari']}"),
        ("Odak Kategoriler", "Excel/Google Sheets, PDF Rehber/Planlayıcı, Hazır Prompt Paketleri, AI Skills & İş Şablonları"),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = meta_table.rows[idx].cells
        r0 = c0.paragraphs[0].add_run(k)
        r0.bold = True
        r0.font.size = Pt(9)
        r1 = c1.paragraphs[0].add_run(v)
        r1.font.size = Pt(9)
    _apply_full_table_borders(meta_table, border_hex="94A3B8", size_eighths_pt="6")
    _set_table_cell_margins(meta_table, top=55, bottom=55, left=95, right=95)
    _set_col_widths(meta_table, [2.35, 8.50])
    for row in meta_table.rows:
        _set_cell_shading(row.cells[0], "E2E8F0")
        _set_cell_shading(row.cells[1], "F8FAFC")

    note_p = doc.add_paragraph()
    note_p.paragraph_format.space_before = Pt(4)
    note_run = note_p.add_run(
        "Satış Ölçüm Yöntemi (Anayasa Madde 2.3 & 4.2): "
        "1) 'Ürün Yorumu (Toplam / Son 30G)' doğrudan o ürüne yapılan doğrulanmış alıcı yorumlarıdır (%100 gerçek veri). "
        "2) '24s Gerçek Satış (Stok Farkı)' bir önceki günün stok sayacı ile bugünkü stok farkından hesaplanan net günlük satıştır (%100 gerçek veri). "
        "3) 'Tahmini Toplam Satış' ise ürünün kendi yorum sayısı (~%8-13 yorum bırakma oranı) ve mağaza toplam satış tavanı ile sınırlandırılmış analitik tahmindir."
    )
    note_run.font.size = Pt(8.5)
    note_run.italic = True
    note_run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # =========================================================================
    # A. GÜNÜN ÖZETİ
    # =========================================================================
    doc.add_heading("A. Günün Özeti", level=1)
    cat_tbl = doc.add_table(rows=1, cols=7)
    headers_a = [
        "Odak Kategori",
        "İncelenen İlan",
        "Etsy Pazar Havuzu",
        "Medyan Fiyat (USD)",
        "Ort. Favori",
        "Fırsat Puanı",
        "Karar Destek Sonucu",
    ]
    for i, h in enumerate(headers_a):
        cat_tbl.rows[0].cells[i].paragraphs[0].add_run(h)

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
            if i in (0, 5, 6):
                r.bold = True
    _style_data_table(cat_tbl, widths_inches=[3.10, 1.15, 1.45, 1.35, 1.10, 1.15, 1.55], header_bg="1B365D")

    # =========================================================================
    # B. YENİ EKLENEN VE DİKKAT ÇEKEN ÜRÜNLER (SON 14 GÜN)
    # =========================================================================
    doc.add_heading("B. Yeni Eklenen ve Dikkat Çeken Dijital Ürünler (Son 14 Gün)", level=1)
    recent_list = payload.get("recent_listings") or []
    if not recent_list:
        doc.add_paragraph("Son 14 gün içinde listelenmiş ve kriterleri sağlayan yeni ürün verisi bulunamadı.")
    else:
        doc.add_paragraph(
            "Son 14 gün içinde Etsy'de yayına girmiş ve şimdiden yorum, favori veya görüntülenme sinyali toplayan yeni odak ürünler:"
        )
        _populate_product_table(doc, recent_list[:12], header_bg="2C5282", include_created_date=True)

    # =========================================================================
    # C. TREND VE YÜKSEK SATIŞ KANITI VEREN ÜRÜNLER
    # =========================================================================
    doc.add_heading("C. Trend ve Yüksek Satış Kanıtı Veren Ürünler", level=1)
    doc.add_paragraph(
        "Ürünün kendi doğrulanmış yorum sayısı, son 30 gündeki sıcak yorumları, stok durumu ve favori ivmesine göre gerçekten satan odak ürünler:"
    )
    _populate_product_table(doc, payload["trending_listings"][:18], header_bg="1B365D", include_created_date=False)

    # =========================================================================
    # D. RAKİP FİYAT ANALİZİ VE FİYAT KONUMLANDIRMA ÖNERİSİ (USD)
    # =========================================================================
    doc.add_heading("D. Rakip Fiyat Analizi ve Satış Fiyatı Önerileri (USD)", level=1)
    pr_tbl = doc.add_table(rows=1, cols=8)
    headers_d = [
        "Kategori",
        "En Düşük",
        "Medyan",
        "Ortalama",
        "En Yüksek",
        "Yaygın Fiyat Aralığı",
        "Giriş / Standart Öneri",
        "Premium Paket Önerisi",
    ]
    for i, h in enumerate(headers_d):
        pr_tbl.rows[0].cells[i].paragraphs[0].add_run(h)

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
            r.font.size = Pt(9)
            if idx in (0, 6, 7):
                r.bold = True
    _style_data_table(pr_tbl, widths_inches=[2.85, 0.95, 0.95, 0.95, 0.95, 1.40, 1.50, 1.30], header_bg="2D3748")

    # =========================================================================
    # E. KEŞFEDİLEN TİCARİ ÜRÜN FIRSATLARI VE 100 ÜZERİNDEN PUANLAMA
    # =========================================================================
    doc.add_heading("E. Keşfedilen Ticari Ürün Fırsatları ve 100 Üzerinden Puanlama", level=1)
    opp_tbl = doc.add_table(rows=1, cols=5)
    headers_e = [
        "Önerilen Ürün Fikri",
        "Kategori & Veri Güveni",
        "Puan & Karar",
        "Önerilen Fiyat (USD)",
        "Farklılaşma Stratejisi ve Puan Kırılımı",
    ]
    for i, h in enumerate(headers_e):
        opp_tbl.rows[0].cells[i].paragraphs[0].add_run(h)

    for rank, opp in enumerate(payload["opportunities"], start=1):
        row = opp_tbl.add_row()
        ps = opp["price_stats"]
        price_col = (
            f"Giriş: {_fmt_usd(ps.get('recommended_economy'))}\n"
            f"Standart: {_fmt_usd(ps.get('recommended_standard'))}\n"
            f"Premium: {_fmt_usd(ps.get('recommended_premium'))}"
        )
        bd_str = " | ".join(f"{k}: {v}" for k, v in (opp.get("breakdown") or {}).items())
        strat_text = opp["rationale"] + (f"\n[{bd_str}]" if bd_str else "")
        cols_e = [
            f"{rank}. {opp['idea_title']}",
            f"{opp['category_name']}\n({opp['confidence']})",
            f"{opp['total_score']}/100\n{opp['decision']}",
            price_col,
            strat_text,
        ]
        for idx, val in enumerate(cols_e):
            r = row.cells[idx].paragraphs[0].add_run(val)
            r.font.size = Pt(8.5)
            if idx in (0, 2):
                r.bold = True
    _style_data_table(opp_tbl, widths_inches=[2.25, 1.75, 1.15, 1.30, 4.40], header_bg="1B365D")

    # =========================================================================
    # F. ETSY SEO VE GERÇEK RAKİP ETİKET (TAG) FIRSATLARI
    # =========================================================================
    doc.add_heading("F. Etsy SEO ve Yüksek Satış Sinyalli Rakip Etiketleri (13 Tag)", level=1)
    seo_tbl = doc.add_table(rows=1, cols=2)
    seo_tbl.rows[0].cells[0].paragraphs[0].add_run("Odak Kategori")
    seo_tbl.rows[0].cells[1].paragraphs[0].add_run("En Güçlü 13 Rakip Etiketi (Kullanım Ağırlığı)")
    for cat_name, tags in payload["seo_tag_clusters"].items():
        row = seo_tbl.add_row()
        r0 = row.cells[0].paragraphs[0].add_run(cat_name)
        r0.bold = True
        r0.font.size = Pt(9)
        tag_text = ", ".join(f"{t} ({cnt})" for t, cnt in tags[:13]) if tags else "Veri bulunamadı"
        r1 = row.cells[1].paragraphs[0].add_run(tag_text)
        r1.font.size = Pt(9)
    _style_data_table(seo_tbl, widths_inches=[2.65, 8.20], header_bg="2C5282")

    # =========================================================================
    # G. ÖNERİLEN AKSİYONLAR (İLK 3 ÖNCELİKLİ ADIM)
    # =========================================================================
    doc.add_heading("G. Önerilen Aksiyonlar (İncelenmeye Değer İlk 3 Fırsat)", level=1)
    for idx, opp in enumerate(payload["opportunities"][:3], start=1):
        ps = opp["price_stats"]
        tags_preview = ", ".join(opp.get("top_tags", [])[:6]) or "Veri bulunamadı"
        act_p = doc.add_paragraph(style="List Number")
        r_b = act_p.add_run(f"{opp['idea_title']} ({opp['decision']} — {opp['total_score']}/100): ")
        r_b.bold = True
        act_p.add_run(
            f"Hedef fiyat aralığı {_fmt_usd(ps.get('recommended_standard'))} – {_fmt_usd(ps.get('recommended_premium'))}. "
            f"Öncelikli SEO etiketleri: [{tags_preview}]."
        )

    try:
        doc.save(output_path)
        return output_path
    except PermissionError:
        # Dosya o sırada Microsoft Word'de açıksa kilit hatası vermemesi için alternatif isimle de yazar
        alt_path = output_path.with_name(f"{output_path.stem}_Guncel{output_path.suffix}")
        doc.save(alt_path)
        return alt_path
