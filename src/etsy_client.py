"""Etsy Open API v3 istemcisi ve odak kategori filtreleme modülü (Anayasa Bölüm 3.1 & 14)."""

from __future__ import annotations

import time
from typing import Any
import requests

from src.config import (
    ETSY_API_BASE,
    ETSY_KEYSTRING,
    ETSY_SHARED_SECRET,
    EXCLUDED_KEYWORDS,
)


class EtsyAPIError(RuntimeError):
    """Etsy Open API v3 hatası."""


class EtsyClient:
    """Resmî Etsy Open API v3 istemcisi (oran sınırlamalı ve güvenli)."""

    def __init__(
        self,
        keystring: str = ETSY_KEYSTRING,
        shared_secret: str = ETSY_SHARED_SECRET,
        min_interval_sec: float = 0.25,
    ) -> None:
        if not keystring or not shared_secret:
            raise EtsyAPIError("ETSY_KEYSTRING veya ETSY_SHARED_SECRET eksik (.env dosyasını kontrol edin).")
        self.api_key_header = f"{keystring}:{shared_secret}"
        self.min_interval_sec = min_interval_sec
        self._last_call_ts = 0.0
        self.session = requests.Session()
        self.session.headers.update(
            {
                "x-api-key": self.api_key_header,
                "Accept": "application/json",
            }
        )
        # Basit döviz kuru önbelleği (USD dönüşümü için açık kur kaynağı)
        self._fx_rates_to_usd: dict[str, float] = {"USD": 1.0}
        self._fx_loaded = False

    def _throttle(self) -> None:
        elapsed = time.monotonic() - self._last_call_ts
        if elapsed < self.min_interval_sec:
            time.sleep(self.min_interval_sec - elapsed)
        self._last_call_ts = time.monotonic()

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._throttle()
        url = f"{ETSY_API_BASE}{path}"
        resp = self.session.get(url, params=params, timeout=20)
        if resp.status_code == 429:
            # Rate limit durumunda kısa bekleme ve tek tekrar
            time.sleep(2.0)
            self._throttle()
            resp = self.session.get(url, params=params, timeout=20)
        if not resp.ok:
            raise EtsyAPIError(f"Etsy API Hatası ({resp.status_code}) [{path}]: {resp.text[:300]}")
        return resp.json()

    def ping(self) -> dict[str, Any]:
        """API bağlantısını doğrular."""
        return self._get("/openapi-ping")

    def _ensure_fx_rates(self) -> None:
        """Farklı para birimlerini USD'ye çevirmek için güncel açık döviz kurlarını yükler."""
        if self._fx_loaded:
            return
        self._fx_loaded = True
        try:
            r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10)
            if r.ok:
                rates = r.json().get("rates", {})
                for code, per_usd in rates.items():
                    if per_usd and per_usd > 0:
                        self._fx_rates_to_usd[code.upper()] = 1.0 / float(per_usd)
        except Exception:
            # Çevrim servisine ulaşılamazsa yalnızca bilinen USD değerleri çevrilir
            pass

    def to_usd(self, amount: float | None, currency_code: str | None) -> float | None:
        if amount is None or not currency_code:
            return None
        code = currency_code.upper()
        if code == "USD":
            return round(amount, 2)
        self._ensure_fx_rates()
        factor = self._fx_rates_to_usd.get(code)
        if factor is None:
            return None
        return round(amount * factor, 2)

    def search_active_listings(
        self,
        keywords: str,
        limit: int = 25,
        offset: int = 0,
        sort_on: str = "score",
        sort_order: str = "desc",
    ) -> dict[str, Any]:
        """Aktif Etsy ilanlarını arar."""
        params: dict[str, Any] = {
            "keywords": keywords,
            "limit": min(max(limit, 1), 100),
            "offset": max(offset, 0),
            "sort_on": sort_on,
            "sort_order": sort_order,
        }
        return self._get("/listings/active", params=params)

    def get_shop(self, shop_id: int) -> dict[str, Any] | None:
        """Mağaza özet verilerini (toplam satış, puan, yorum sayısı) getirir."""
        try:
            return self._get(f"/shops/{shop_id}")
        except EtsyAPIError:
            return None

    def get_listing_reviews(self, listing_id: int, limit: int = 10) -> list[dict[str, Any]]:
        """Ürün yorumlarını getirir."""
        try:
            data = self._get(f"/listings/{listing_id}/reviews", params={"limit": limit})
            return data.get("results", [])
        except EtsyAPIError:
            return []

    def get_listing_review_stats(self, listing_id: int, now_ts: float) -> dict[str, Any]:
        """
        Ürünün kendisine ait gerçek toplam yorum sayısını, son 30 gündeki sıcak yorum adedini
        ve varsa düşük puanlı (1-3 yıldız) müşteri şikayet örneklerini getirir.
        """
        try:
            data = self._get(f"/listings/{listing_id}/reviews", params={"limit": 100})
            total_count = int(data.get("count") or 0)
            results = data.get("results") or []
            cutoff_30d = now_ts - (30.0 * 86400.0)
            last_30d = 0
            low_reviews: list[str] = []
            for r in results:
                ts = r.get("created_timestamp") or r.get("create_timestamp") or 0
                if ts and float(ts) >= cutoff_30d:
                    last_30d += 1
                rating = r.get("rating")
                txt = (r.get("review") or "").strip()
                if rating is not None and int(rating) <= 3 and txt and len(low_reviews) < 3:
                    low_reviews.append(f"({rating}★) {txt[:160]}")
            return {
                "product_review_count": total_count,
                "reviews_last_30d": last_30d,
                "low_rating_samples": low_reviews,
            }
        except EtsyAPIError:
            return {
                "product_review_count": None,
                "reviews_last_30d": None,
                "low_rating_samples": [],
            }


def is_in_target_scope(raw_listing: dict[str, Any]) -> bool:
    """
    Anayasa Bölüm 2.1:
    1) Fiziksel kargo ürünlerini eler, dijital/download ürünleri tutar.
    2) Kapsam dışı (3D print, SVG cut file, clipart, wall art vb.) ürünleri eler.
    """
    listing_type = str(raw_listing.get("listing_type", "")).lower()
    # Etsy v3'te dijital ürünler 'download' veya 'both' olarak işaretlenir
    if listing_type and listing_type not in {"download", "both"}:
        return False

    title = str(raw_listing.get("title", "")).lower()
    tags = " ".join(str(t).lower() for t in (raw_listing.get("tags") or []))
    combined = f"{title} {tags}"

    for bad_kw in EXCLUDED_KEYWORDS:
        if bad_kw in combined:
            return False

    return True


def parse_price(price_obj: dict[str, Any] | None) -> tuple[float | None, str | None]:
    """Etsy Money objesini (amount / divisor, currency_code) çözer."""
    if not price_obj:
        return None, None
    amount = price_obj.get("amount")
    divisor = price_obj.get("divisor") or 100
    currency = price_obj.get("currency_code")
    if amount is None or divisor == 0:
        return None, currency
    return round(float(amount) / float(divisor), 2), currency
