"""SQLite veritabanı, ürün tarihçesi ve günlük stok düşüşünden gerçek satış takip modülü."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DATA_DIR, DB_PATH


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, col_type: str) -> None:
    cols = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type};")


def init_db(db_path: Path = DB_PATH) -> None:
    """Veritabanı tablolarını oluşturur ve eksik sütunları güvenli şekilde ekler."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS shops (
                shop_id INTEGER PRIMARY KEY,
                shop_name TEXT,
                shop_url TEXT,
                num_favorers INTEGER,
                transaction_sold_count INTEGER,
                review_count INTEGER,
                review_average REAL,
                currency_code TEXT,
                first_seen_at TEXT NOT NULL,
                last_seen_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS listings (
                listing_id INTEGER PRIMARY KEY,
                shop_id INTEGER,
                category_slug TEXT NOT NULL,
                category_name TEXT NOT NULL,
                search_query TEXT,
                title TEXT NOT NULL,
                description TEXT,
                url TEXT NOT NULL,
                listing_type TEXT,
                price_usd REAL,
                original_currency TEXT,
                original_price REAL,
                views INTEGER,
                num_favorers INTEGER,
                quantity INTEGER,
                product_review_count INTEGER,
                reviews_last_30d INTEGER,
                est_sales_min INTEGER,
                est_sales_max INTEGER,
                tags_json TEXT,
                created_timestamp INTEGER,
                original_creation_timestamp INTEGER,
                last_modified_timestamp INTEGER,
                first_seen_date TEXT NOT NULL,
                last_seen_date TEXT NOT NULL,
                times_seen INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS listing_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                listing_id INTEGER NOT NULL,
                snapshot_date TEXT NOT NULL,
                price_usd REAL,
                views INTEGER,
                num_favorers INTEGER,
                quantity INTEGER,
                product_review_count INTEGER,
                reviews_last_30d INTEGER,
                daily_stock_sales INTEGER,
                shop_sold_count INTEGER,
                demand_score REAL,
                UNIQUE(listing_id, snapshot_date),
                FOREIGN KEY(listing_id) REFERENCES listings(listing_id)
            );

            CREATE TABLE IF NOT EXISTS research_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_date TEXT NOT NULL,
                started_at TEXT NOT NULL,
                finished_at TEXT,
                status TEXT NOT NULL,
                scanned_count INTEGER DEFAULT 0,
                new_discoveries_count INTEGER DEFAULT 0,
                report_path TEXT,
                error_message TEXT
            );
            """
        )
        # Mevcut veritabanı için güvenli şema yükseltmesi
        for col, ctype in [
            ("product_review_count", "INTEGER"),
            ("reviews_last_30d", "INTEGER"),
            ("est_sales_min", "INTEGER"),
            ("est_sales_max", "INTEGER"),
        ]:
            _ensure_column(conn, "listings", col, ctype)

        for col, ctype in [
            ("product_review_count", "INTEGER"),
            ("reviews_last_30d", "INTEGER"),
            ("daily_stock_sales", "INTEGER"),
        ]:
            _ensure_column(conn, "listing_snapshots", col, ctype)


def upsert_shop(conn: sqlite3.Connection, shop: dict[str, Any], now_iso: str) -> None:
    if not shop or not shop.get("shop_id"):
        return
    conn.execute(
        """
        INSERT INTO shops (
            shop_id, shop_name, shop_url, num_favorers,
            transaction_sold_count, review_count, review_average,
            currency_code, first_seen_at, last_seen_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(shop_id) DO UPDATE SET
            shop_name = COALESCE(excluded.shop_name, shops.shop_name),
            shop_url = COALESCE(excluded.shop_url, shops.shop_url),
            num_favorers = COALESCE(excluded.num_favorers, shops.num_favorers),
            transaction_sold_count = COALESCE(excluded.transaction_sold_count, shops.transaction_sold_count),
            review_count = COALESCE(excluded.review_count, shops.review_count),
            review_average = COALESCE(excluded.review_average, shops.review_average),
            currency_code = COALESCE(excluded.currency_code, shops.currency_code),
            last_seen_at = excluded.last_seen_at
        """,
        (
            shop.get("shop_id"),
            shop.get("shop_name"),
            shop.get("url"),
            shop.get("num_favorers"),
            shop.get("transaction_sold_count"),
            shop.get("review_count"),
            shop.get("review_average"),
            shop.get("currency_code"),
            now_iso,
            now_iso,
        ),
    )


def upsert_listing_and_snapshot(
    conn: sqlite3.Connection,
    item: dict[str, Any],
    run_date: str,
) -> dict[str, Any]:
    """
    Ürünü kaydeder veya günceller; önceki günün snapshot'ı ile karşılaştırarak
    stok düşüşünden gerçek 24 saatlik satış sayısını, favori ve yorum artışını hesaplar.
    """
    listing_id = item["listing_id"]
    existing = conn.execute(
        "SELECT first_seen_date, price_usd, num_favorers, views, times_seen FROM listings WHERE listing_id = ?",
        (listing_id,),
    ).fetchone()

    prev_snap = conn.execute(
        """
        SELECT snapshot_date, price_usd, num_favorers, views, quantity, product_review_count, shop_sold_count
        FROM listing_snapshots
        WHERE listing_id = ? AND snapshot_date < ?
        ORDER BY snapshot_date DESC LIMIT 1
        """,
        (listing_id, run_date),
    ).fetchone()

    is_new_discovery = existing is None
    tags_json = json.dumps(item.get("tags", []), ensure_ascii=False)

    # Günlük stok (quantity) düşüşünden gerçek satış hesabı
    daily_stock_sales: int | None = None
    daily_stock_status = "İlk takip günü"
    curr_qty = item.get("quantity")
    if prev_snap is not None and curr_qty is not None and prev_snap["quantity"] is not None:
        prev_qty = int(prev_snap["quantity"])
        curr_qty_int = int(curr_qty)
        if curr_qty_int < prev_qty:
            diff = prev_qty - curr_qty_int
            if diff <= 300:
                daily_stock_sales = diff
                daily_stock_status = f"{diff} adet"
            else:
                daily_stock_status = "Manuel stok değişimi"
        elif curr_qty_int > prev_qty:
            daily_stock_status = "Stok yenilendi"
        else:
            daily_stock_sales = 0
            daily_stock_status = "0 adet"

    if is_new_discovery:
        conn.execute(
            """
            INSERT INTO listings (
                listing_id, shop_id, category_slug, category_name, search_query,
                title, description, url, listing_type, price_usd,
                original_currency, original_price, views, num_favorers, quantity,
                product_review_count, reviews_last_30d, est_sales_min, est_sales_max,
                tags_json, created_timestamp, original_creation_timestamp,
                last_modified_timestamp, first_seen_date, last_seen_date, times_seen
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                listing_id,
                item.get("shop_id"),
                item["category_slug"],
                item["category_name"],
                item.get("search_query"),
                item["title"],
                item.get("description"),
                item["url"],
                item.get("listing_type"),
                item.get("price_usd"),
                item.get("original_currency"),
                item.get("original_price"),
                item.get("views"),
                item.get("num_favorers"),
                curr_qty,
                item.get("product_review_count"),
                item.get("reviews_last_30d"),
                item.get("est_sales_min"),
                item.get("est_sales_max"),
                tags_json,
                item.get("created_timestamp"),
                item.get("original_creation_timestamp"),
                item.get("last_modified_timestamp"),
                run_date,
                run_date,
            ),
        )
    else:
        conn.execute(
            """
            UPDATE listings SET
                shop_id = COALESCE(?, shop_id),
                title = ?,
                description = COALESCE(?, description),
                url = ?,
                price_usd = ?,
                original_currency = ?,
                original_price = ?,
                views = ?,
                num_favorers = ?,
                quantity = ?,
                product_review_count = COALESCE(?, product_review_count),
                reviews_last_30d = COALESCE(?, reviews_last_30d),
                est_sales_min = COALESCE(?, est_sales_min),
                est_sales_max = COALESCE(?, est_sales_max),
                tags_json = ?,
                last_modified_timestamp = ?,
                last_seen_date = ?,
                times_seen = times_seen + 1
            WHERE listing_id = ?
            """,
            (
                item.get("shop_id"),
                item["title"],
                item.get("description"),
                item["url"],
                item.get("price_usd"),
                item.get("original_currency"),
                item.get("original_price"),
                item.get("views"),
                item.get("num_favorers"),
                curr_qty,
                item.get("product_review_count"),
                item.get("reviews_last_30d"),
                item.get("est_sales_min"),
                item.get("est_sales_max"),
                tags_json,
                item.get("last_modified_timestamp"),
                run_date,
                listing_id,
            ),
        )

    conn.execute(
        """
        INSERT INTO listing_snapshots (
            listing_id, snapshot_date, price_usd, views,
            num_favorers, quantity, product_review_count, reviews_last_30d,
            daily_stock_sales, shop_sold_count, demand_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(listing_id, snapshot_date) DO UPDATE SET
            price_usd = excluded.price_usd,
            views = excluded.views,
            num_favorers = excluded.num_favorers,
            quantity = excluded.quantity,
            product_review_count = COALESCE(excluded.product_review_count, listing_snapshots.product_review_count),
            reviews_last_30d = COALESCE(excluded.reviews_last_30d, listing_snapshots.reviews_last_30d),
            daily_stock_sales = excluded.daily_stock_sales,
            shop_sold_count = COALESCE(excluded.shop_sold_count, listing_snapshots.shop_sold_count),
            demand_score = excluded.demand_score
        """,
        (
            listing_id,
            run_date,
            item.get("price_usd"),
            item.get("views"),
            item.get("num_favorers"),
            curr_qty,
            item.get("product_review_count"),
            item.get("reviews_last_30d"),
            daily_stock_sales,
            item.get("shop_sold_count"),
            item.get("demand_score"),
        ),
    )

    fav_delta = None
    views_delta = None
    price_delta = None
    if prev_snap is not None:
        if item.get("num_favorers") is not None and prev_snap["num_favorers"] is not None:
            fav_delta = item["num_favorers"] - prev_snap["num_favorers"]
        if item.get("views") is not None and prev_snap["views"] is not None:
            views_delta = item["views"] - prev_snap["views"]
        if item.get("price_usd") is not None and prev_snap["price_usd"] is not None:
            price_delta = round(item["price_usd"] - prev_snap["price_usd"], 2)

    return {
        "is_new_discovery": is_new_discovery,
        "fav_delta": fav_delta,
        "views_delta": views_delta,
        "price_delta": price_delta,
        "daily_stock_sales": daily_stock_sales,
        "daily_stock_status": daily_stock_status,
    }


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
