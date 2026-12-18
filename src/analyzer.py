"""Etsy odak kategori tarama, talep puanlama, SEO etiket ve fiyat analizi motoru."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import statistics
from typing import Any

TR_TZ = timezone(timedelta(hours=3))

from src.config import TARGET_CATEGORIES
from src.database import (
    get_connection,
    init_db,
    upsert_listing_and_snapshot,
    upsert_shop,
    utc_now_iso,
)
from src.etsy_client import EtsyClient, is_in_target_scope, parse_price


def compute_age_days(created_ts: int | None, now_ts: float) -> float:
    if not created_ts or created_ts <= 0:
        return 365.0
    diff_days = (now_ts - float(created_ts)) / 86400.0
    return max(diff_days, 1.0)


def compute_demand_metrics(item: dict[str, Any], now_ts: float) -> dict[str, Any]:
    """
    Gerçek API sinyallerinden (favori, görüntülenme, ilan yaşı, mağaza satışı)
    şeffaf talep hızı ve 100 üzerinden analitik fırsat göstergesi üretir.
    (Anayasa Bölüm 2.3 & 6.1: Tahmin değil, mevcut sinyallerin analitik skorudur.)
    """
    orig_ts = item.get("original_creation_timestamp") or item.get("created_timestamp")
    age_days = compute_age_days(orig_ts, now_ts)
    favs = int(item.get("num_favorers") or 0)
    views = int(item.get("views") or 0)

    favs_per_30d = round((favs / age_days) * 30.0, 2)
    views_per_30d = round((views / age_days) * 30.0, 2)
    fav_rate_pct = round((favs / views) * 100.0, 2) if views >= 10 else None

    # Talep sinyali skoru (0 - 100 arası analitik gösterge)
    # Hem toplam favori hacmini hem de aylık favori toplama hızını ödüllendirir
    vol_points = min(45.0, (favs ** 0.5) * 4.5)
    vel_points = min(40.0, (favs_per_30d ** 0.5) * 6.5)
    view_points = min(15.0, (views_per_30d ** 0.5) * 0.9)
    demand_score = round(min(100.0, vol_points + vel_points + view_points), 1)

    return {
        "age_days": round(age_days, 1),
        "favs_per_30d": favs_per_30d,
        "views_per_30d": views_per_30d,
        "fav_rate_pct": fav_rate_pct,
        "demand_score": demand_score,
    }


def summarize_prices(prices: list[float]) -> dict[str, Any]:
    """Anayasa Bölüm 7.1 & 7.2: Rakip fiyat istatistikleri ve 3 kademeli fiyat önerisi."""
    clean = sorted(p for p in prices if p is not None and 0.5 <= p <= 500.0)
    if not clean:
        return {
            "count": 0,
            "min": None,
            "max": None,
            "median": None,
            "mean": None,
            "common_range": "Veri bulunamadı",
            "recommended_economy": None,
            "recommended_standard": None,
            "recommended_premium": None,
        }

    n = len(clean)
    q1 = clean[max(0, int(n * 0.25))]
    med = round(statistics.median(clean), 2)
    q3 = clean[min(n - 1, int(n * 0.75))]
    mean_val = round(statistics.mean(clean), 2)

    # 3 kademeli satış fiyatı önerisi (USD)
    econ = round(max(2.99, q1 * 0.95), 2)
    std = round(med, 2)
    prem = round(max(med * 1.45, q3 * 1.15), 2)

    return {
        "count": n,
        "min": round(clean[0], 2),
        "max": round(clean[-1], 2),
        "median": med,
        "mean": mean_val,
        "common_range": f"${q1:.2f} – ${q3:.2f}",
        "recommended_economy": econ,
        "recommended_standard": std,
        "recommended_premium": prem,
    }


def evaluate_category_opportunity(
    cat_name: str,
    cat_slug: str,
    items: list[dict[str, Any]],
    price_stats: dict[str, Any],
    top_tags: list[tuple[str, int]],
) -> dict[str, Any]:
    """
    Anayasa Bölüm 6.1 ve Bölüm 16:
    100 üzerinden ağırlıklı puanlama ve Karar Destek etiketi üretir.
    Ağırlıklar:
    - Talep ve satılabilirlik göstergeleri: 30
    - Rekabet avantajı: 15
    - Farklılaşma potansiyeli: 15
    - Fiyat potansiyeli ve algılanan değer: 10
    - SEO potansiyeli: 10
    - Üretim kolaylığı: 10
    - Tekrar satılabilirlik / paketlenebilirlik: 5
    - Güncelleme ve destek kolaylığı: 5
    """
    if len(items) < 5:
        return {
            "category_name": cat_name,
            "category_slug": cat_slug,
            "total_score": 0.0,
            "decision": "VERİ YETERSİZ",
            "confidence": "Düşük (İncelenen ürün < 5)",
            "breakdown": {},
            "idea_title": f"{cat_name} — Veri Bekleniyor",
            "rationale": "Güvenilir ticari değerlendirme için yeterli doğrulanmış ürün verisi toplanamadı.",
            "top_tags": [t for t, _ in top_tags[:8]],
            "price_stats": price_stats,
        }

    top_slice = sorted(items, key=lambda x: x["demand_score"], reverse=True)[:10]
    avg_top_demand = statistics.mean(x["demand_score"] for x in top_slice)
    young_winners = [x for x in items if x["age_days"] <= 60 and (x.get("num_favorers") or 0) >= 3]
    median_price = price_stats.get("median") or 5.0

    # 1) Talep ve satılabilirlik (0-30)
    s_demand = round(min(30.0, (avg_top_demand / 100.0) * 26.0 + min(4.0, len(young_winners) * 0.8)), 1)

    # 2) Rekabet avantajı (0-15): Genç ilanların (<=60 gün) favori alabilme başarısı yeni satıcıya alan olduğunu gösterir
    s_comp = round(min(15.0, 6.5 + min(8.5, len(young_winners) * 1.4)), 1)

    # 3) Farklılaşma potansiyeli (0-15): Bundle/otomasyon/dashboard/rehber birleştirme imkânı
    diff_base = {
        "excel_sheets": 13.0,
        "ai_skills_agents": 13.5,
        "prompt_packs": 11.0,
        "pdf_guides_workbooks": 11.5,
        "business_notion_templates": 12.5,
    }.get(cat_slug, 11.5)
    s_diff = round(diff_base, 1)

    # 4) Fiyat potansiyeli ve algılanan değer (0-10)
    s_price = round(min(10.0, max(3.5, (median_price / 18.0) * 8.5)), 1)

    # 5) SEO potansiyeli (0-10): Zengin uzun kuyruklu etiket çeşitliliği
    unique_tag_count = len(top_tags)
    s_seo = round(min(10.0, 5.0 + min(5.0, unique_tag_count / 12.0)), 1)

    # 6) Üretim kolaylığı (0-10)
    prod_ease = {
        "prompt_packs": 9.0,
        "pdf_guides_workbooks": 8.5,
        "excel_sheets": 7.5,
        "business_notion_templates": 8.0,
        "ai_skills_agents": 7.5,
    }.get(cat_slug, 8.0)

    # 7) Tekrar satılabilirlik / paketlenebilirlik (0-5)
    s_resell = 4.8

    # 8) Güncelleme ve destek kolaylığı (0-5)
    s_support = 4.2 if cat_slug not in {"ai_skills_agents"} else 3.6

    total_score = round(
        s_demand + s_comp + s_diff + s_price + s_seo + prod_ease + s_resell + s_support,
        1,
    )

    if total_score >= 72.0 and s_demand >= 15.0:
        decision = "YÜKSEK POTANSİYEL"
    elif total_score >= 58.0:
        decision = "ARAŞTIRILMALI"
    else:
        decision = "DÜŞÜK POTANSİYEL"

    confidence = "Yüksek (Resmî Etsy API v3 — " + f"{len(items)} doğrulanmış ilan)" if len(items) >= 15 else f"Orta ({len(items)} ilan)"

    # Kategoriye özgü somut, farklılaştırılmış ürün fikri şablonu
    tag_hint = ", ".join(t for t, _ in top_tags[:4]) if top_tags else "niş iş şablonu"
    idea_templates = {
        "excel_sheets": (
            "Çift Uyumlu (Excel + Google Sheets) Otomatik İş/Finans Dashboard Paketi",
            f"Rakiplerde tek format satılan tablolar yerine hem Excel (.xlsx) hem Google Sheets bağlantısı ve adım adım PDF kurulum kılavuzu içeren paket. Öne çıkan etiket sinyalleri: {tag_hint}.",
        ),
        "pdf_guides_workbooks": (
            "Uygulamalı İş/Verimlilik PDF Çalışma Kitabı (Workbook) + Kontrol Listesi Paketi",
            f"Salt okuma metni yerine doldurulabilir kontrol listeleri, aksiyon planları ve örnek şablonlarla desteklenen profesyonel İngilizce PDF rehber. Öne çıkan etiket sinyalleri: {tag_hint}.",
        ),
        "prompt_packs": (
            "Meslek/Sektör Odaklı Test Edilmiş AI Prompt Kütüphanesi (PDF + Excel/Notion İndeksli)",
            f"Rastgele genel prompt listeleri yerine belirli bir iş problemini çözen, örnek çıktı ekran görüntülü ve kopyalanabilir tablolu prompt paketi. Öne çıkan etiket sinyalleri: {tag_hint}.",
        ),
        "ai_skills_agents": (
            "Hazır Kurulumlu AI Agent / Otomasyon İş Akışı ve Sistem Talimat Paketi",
            f"Küçük işletmeler ve içerik üreticileri için kopyala-kullan sistem talimatları, iş akışı şeması ve hata giderme PDF rehberi içeren AI Skill paketi. Öne çıkan etiket sinyalleri: {tag_hint}.",
        ),
        "business_notion_templates": (
            "Küçük İşletme / Freelancer Müşteri & Operasyon Yönetim Şablon Paketi (SOP + Takip)",
            f"Müşteri karşılama (onboarding), proje takibi ve hazır SOP dokümanlarını tek pakette birleştiren global KOBİ şablonu. Öne çıkan etiket sinyalleri: {tag_hint}.",
        ),
    }
    idea_title, rationale = idea_templates.get(
        cat_slug,
        (f"{cat_name} Odaklı Farklılaştırılmış Paket", f"Öne çıkan arama etiketleri: {tag_hint}."),
    )

    return {
        "category_name": cat_name,
        "category_slug": cat_slug,
        "total_score": total_score,
        "decision": decision,
        "confidence": confidence,
        "young_winners_count": len(young_winners),
        "idea_title": idea_title,
        "rationale": rationale,
        "top_tags": [t for t, _ in top_tags[:10]],
        "price_stats": price_stats,
        "breakdown": {
            "Talep ve satılabilirlik (30)": s_demand,
            "Rekabet avantajı (15)": s_comp,
            "Farklılaşma potansiyeli (15)": s_diff,
            "Fiyat potansiyeli (10)": s_price,
            "SEO potansiyeli (10)": s_seo,
            "Üretim kolaylığı (10)": prod_ease,
            "Tekrar satılabilirlik (5)": s_resell,
            "Güncelleme/destek kolaylığı (5)": s_support,
        },
    }


def run_market_research(
    per_query_score_limit: int = 25,
    per_query_new_limit: int = 15,
    shop_enrich_top_n: int = 40,
) -> dict[str, Any]:
    """
    Odak kategorilerde Etsy API v3 taraması yapar, veritabanına işler ve
    Word rapor motoru için tüm doğrulanmış bulguları döner.
    """
    init_db()
    client = EtsyClient()
    ping_info = client.ping()

    now_dt = datetime.now(TR_TZ)
    now_ts = now_dt.timestamp()
    run_date = now_dt.strftime("%Y-%m-%d")
    started_iso = utc_now_iso()

    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO research_runs (run_date, started_at, status) VALUES (?, ?, ?)",
            (run_date, started_iso, "RUNNING"),
        )
        run_id = cur.lastrowid

    seen_in_run: dict[int, dict[str, Any]] = {}
    total_api_results_map: dict[str, int] = {}

    try:
        for cat in TARGET_CATEGORIES:
            cat_slug = cat["slug"]
            cat_name = cat["name"]
            cat_market_totals = []

            for q in cat["queries"]:
                # 1) Popüler / yüksek alaka düzeyli ürünler
                res_score = client.search_active_listings(
                    keywords=q,
                    limit=per_query_score_limit,
                    sort_on="score",
                    sort_order="desc",
                )
                if res_score.get("count") is not None:
                    cat_market_totals.append(int(res_score["count"]))

                # 2) Yeni eklenen dijital ürünler
                res_new = client.search_active_listings(
                    keywords=q,
                    limit=per_query_new_limit,
                    sort_on="created",
                    sort_order="desc",
                )

                for raw in res_score.get("results", []) + res_new.get("results", []):
                    lid = raw.get("listing_id")
                    if not lid or lid in seen_in_run:
                        continue
                    if not is_in_target_scope(raw):
                        continue

                    orig_price, orig_curr = parse_price(raw.get("price"))
                    price_usd = client.to_usd(orig_price, orig_curr)
                    metrics = compute_demand_metrics(raw, now_ts)

                    orig_ts = raw.get("original_creation_timestamp") or raw.get("created_timestamp")
                    created_date_str = (
                        datetime.fromtimestamp(orig_ts, tz=timezone.utc).strftime("%Y-%m-%d")
                        if orig_ts
                        else "Veri bulunamadı"
                    )

                    seen_in_run[lid] = {
                        "listing_id": lid,
                        "shop_id": raw.get("shop_id"),
                        "category_slug": cat_slug,
                        "category_name": cat_name,
                        "search_query": q,
                        "title": (raw.get("title") or "").strip(),
                        "description": (raw.get("description") or "").strip()[:1500],
                        "url": raw.get("url") or f"https://www.etsy.com/listing/{lid}",
                        "listing_type": raw.get("listing_type"),
                        "price_usd": price_usd,
                        "original_currency": orig_curr,
                        "original_price": orig_price,
                        "views": raw.get("views"),
                        "num_favorers": raw.get("num_favorers"),
                        "quantity": raw.get("quantity"),
                        "tags": raw.get("tags") or [],
                        "created_timestamp": raw.get("created_timestamp"),
                        "original_creation_timestamp": orig_ts,
                        "created_date_str": created_date_str,
                        "last_modified_timestamp": raw.get("last_modified_timestamp"),
                        **metrics,
                    }

            total_api_results_map[cat_slug] = max(cat_market_totals) if cat_market_totals else 0

        all_items = list(seen_in_run.values())

        # Öne çıkan ürünlerin mağaza bilgilerini (toplam mağaza satışı, puanı, adı) zenginleştir
        top_for_shops = sorted(
            all_items,
            key=lambda x: (x["demand_score"], -(x["age_days"])),
            reverse=True,
        )[:shop_enrich_top_n]
        newest_for_shops = sorted(
            [x for x in all_items if x["age_days"] <= 14],
            key=lambda x: ((x.get("num_favorers") or 0) * 5 + (x.get("views") or 0)),
            reverse=True,
        )[:20]

        shop_ids_to_fetch = {
            x["shop_id"] for x in (top_for_shops + newest_for_shops) if x.get("shop_id")
        }
        shop_cache: dict[int, dict[str, Any]] = {}
        for sid in shop_ids_to_fetch:
            s_data = client.get_shop(sid)
            if s_data:
                shop_cache[sid] = s_data

        # Veritabanına kaydet ve geçmiş karşılaştırmasını al
        new_discoveries_count = 0
        now_iso = utc_now_iso()
        with get_connection() as conn:
            for s_data in shop_cache.values():
                upsert_shop(conn, s_data, now_iso)

            for item in all_items:
                sid = item.get("shop_id")
                s_info = shop_cache.get(sid) if sid else None
                item["shop_name"] = s_info.get("shop_name") if s_info else None
                item["shop_url"] = s_info.get("url") if s_info else None
                item["shop_sold_count"] = s_info.get("transaction_sold_count") if s_info else None
                item["shop_review_count"] = s_info.get("review_count") if s_info else None
                item["shop_review_average"] = s_info.get("review_average") if s_info else None
                item["shop_country"] = s_info.get("shop_location_country_iso") if s_info else None

                diff_info = upsert_listing_and_snapshot(conn, item, run_date)
                item.update(diff_info)
                if diff_info["is_new_discovery"]:
                    new_discoveries_count += 1

        # Kategori bazlı analizler
        by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in all_items:
            by_cat[item["category_slug"]].append(item)

        category_summaries = []
        opportunities = []
        seo_tag_clusters: dict[str, list[tuple[str, int]]] = {}

        for cat in TARGET_CATEGORIES:
            c_slug = cat["slug"]
            c_name = cat["name"]
            c_items = by_cat.get(c_slug, [])
            prices = [x["price_usd"] for x in c_items if x.get("price_usd") is not None]
            p_stats = summarize_prices(prices)

            # Yüksek talep gören ürünlerin etiketlerini ağırlıklı say
            tag_counter: Counter[str] = Counter()
            sorted_c = sorted(c_items, key=lambda x: x["demand_score"], reverse=True)
            for idx, it in enumerate(sorted_c[:35]):
                weight = 2 if idx < 12 else 1
                for tg in it.get("tags") or []:
                    clean_tg = str(tg).strip().lower()
                    if len(clean_tg) >= 3:
                        tag_counter[clean_tg] += weight

            top_tags = tag_counter.most_common(15)
            seo_tag_clusters[c_name] = top_tags

            avg_favs = round(statistics.mean((x.get("num_favorers") or 0) for x in c_items), 1) if c_items else 0.0
            avg_views = round(statistics.mean((x.get("views") or 0) for x in c_items), 1) if c_items else 0.0

            opp = evaluate_category_opportunity(c_name, c_slug, c_items, p_stats, top_tags)
            opportunities.append(opp)

            category_summaries.append(
                {
                    "slug": c_slug,
                    "name": c_name,
                    "scanned_count": len(c_items),
                    "market_pool_estimate": total_api_results_map.get(c_slug, 0),
                    "price_stats": p_stats,
                    "avg_favorers": avg_favs,
                    "avg_views": avg_views,
                    "opportunity_score": opp["total_score"],
                    "decision": opp["decision"],
                }
            )

        opportunities.sort(key=lambda x: x["total_score"], reverse=True)

        # Yeni eklenen dikkat çekici ürünler (Son 14 günde açılmış, ilgi görenler)
        recent_listings = [x for x in all_items if x["age_days"] <= 14]
        recent_listings.sort(
            key=lambda x: ((x.get("num_favorers") or 0) * 10 + (x.get("views") or 0), -x["age_days"]),
            reverse=True,
        )

        # En güçlü talep sinyali veren popüler/trend ürünler
        trending_listings = sorted(
            all_items,
            key=lambda x: (x["demand_score"], x.get("favs_per_30d") or 0),
            reverse=True,
        )

        result_payload = {
            "run_id": run_id,
            "run_date": run_date,
            "generated_at_utc": utc_now_iso(),
            "application_id": ping_info.get("application_id"),
            "scanned_total": len(all_items),
            "new_discoveries_count": new_discoveries_count,
            "shops_enriched_count": len(shop_cache),
            "category_summaries": category_summaries,
            "recent_listings": recent_listings[:15],
            "trending_listings": trending_listings[:20],
            "opportunities": opportunities,
            "seo_tag_clusters": seo_tag_clusters,
        }
        return result_payload

    except Exception as exc:
        with get_connection() as conn:
            conn.execute(
                "UPDATE research_runs SET finished_at = ?, status = ?, error_message = ? WHERE id = ?",
                (utc_now_iso(), "FAILED", str(exc)[:500], run_id),
            )
        raise


def mark_run_completed(run_id: int, scanned: int, new_disc: int, report_path: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE research_runs
            SET finished_at = ?, status = 'COMPLETED',
                scanned_count = ?, new_discoveries_count = ?, report_path = ?
            WHERE id = ?
            """,
            (utc_now_iso(), scanned, new_disc, report_path, run_id),
        )
