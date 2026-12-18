"""Günlük Etsy Dijital Ürün İstihbarat Sistemi — Ana Çalıştırıcı."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.analyzer import mark_run_completed, run_market_research
from src.report_docx import generate_daily_word_report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Etsy Dijital Ürün Pazar Araştırma ve Word (.docx) Rapor Üreticisi"
    )
    parser.add_argument(
        "--score-limit",
        type=int,
        default=25,
        help="Her arama sorgusu için çekilecek popüler ilan sayısı (varsayılan: 25)",
    )
    parser.add_argument(
        "--new-limit",
        type=int,
        default=15,
        help="Her arama sorgusu için çekilecek yeni ilan sayısı (varsayılan: 15)",
    )
    parser.add_argument(
        "--shop-limit",
        type=int,
        default=35,
        help="Mağaza satış detayı sorgulanacak öne çıkan ilan sayısı (varsayılan: 35)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="",
        help="Özel çıktı Word (.docx) dosya yolu (boş bırakılırsa raporlar/YYYY-MM-DD_Gunluk_Etsy_Raporu.docx)",
    )
    args = parser.parse_args()

    print("[1/3] Etsy Open API v3 üzerinden odak kategoriler taranıyor...")
    payload = run_market_research(
        per_query_score_limit=args.score_limit,
        per_query_new_limit=args.new_limit,
        shop_enrich_top_n=args.shop_limit,
    )
    print(
        f"[2/3] Tarama tamamlandı: {payload['scanned_total']} odak ürün incelendi "
        f"({payload['new_discoveries_count']} yeni keşif)."
    )

    out_path = Path(args.output) if args.output else None
    saved_report = generate_daily_word_report(payload, output_path=out_path)
    mark_run_completed(
        run_id=payload["run_id"],
        scanned=payload["scanned_total"],
        new_disc=payload["new_discoveries_count"],
        report_path=str(saved_report),
    )
    print(f"[3/3] Word raporu oluşturuldu: {saved_report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
