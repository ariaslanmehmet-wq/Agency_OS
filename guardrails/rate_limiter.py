"""
Agency OS V3.0 — Rate Limiter
================================
API çağrıları, e-posta gönderimi ve LLM kullanımını sınırlar.
"""

import time
from collections import defaultdict
from datetime import datetime, timedelta


class RateLimiter:
    """
    Rate limiter — aşırı kullanımı engeller.
    
    Kullanım:
        limiter = RateLimiter()
        if limiter.allow("email_send", max_per_hour=30):
            send_email(...)
        else:
            print("Rate limit aşıldı!")
    """

    # Varsayılan limitler
    DEFAULT_LIMITS = {
        "email_send": {"per_hour": 30, "per_day": 100},
        "email_send_batch": {"per_hour": 5, "per_day": 10},
        "llm_call": {"per_hour": 100, "per_day": 500},
        "web_search": {"per_hour": 60, "per_day": 200},
        "web_scrape": {"per_hour": 30, "per_day": 100},
        "payment_link": {"per_hour": 10, "per_day": 30},
        "api_call": {"per_hour": 200, "per_day": 1000},
    }

    def __init__(self):
        self._counters: dict = defaultdict(list)

    def allow(self, action: str, max_per_hour: int = None, max_per_day: int = None) -> bool:
        """
        Aksiyonun rate limit içinde olup olmadığını kontrol eder.
        """
        now = datetime.now()

        # Varsayılan limitleri kullan
        limits = self.DEFAULT_LIMITS.get(action, {"per_hour": 100, "per_day": 500})
        hourly_limit = max_per_hour or limits.get("per_hour", 100)
        daily_limit = max_per_day or limits.get("per_day", 500)

        # Eski kayıtları temizle
        cutoff_hour = now - timedelta(hours=1)
        cutoff_day = now - timedelta(days=1)
        self._counters[action] = [t for t in self._counters[action] if t > cutoff_day]

        # Saatlik kontrol
        hourly_count = sum(1 for t in self._counters[action] if t > cutoff_hour)
        if hourly_count >= hourly_limit:
            print(f"⚠️ [RateLimit] {action}: Saatlik limit aşıldı ({hourly_count}/{hourly_limit})")
            return False

        # Günlük kontrol
        daily_count = len(self._counters[action])
        if daily_count >= daily_limit:
            print(f"⚠️ [RateLimit] {action}: Günlük limit aşıldı ({daily_count}/{daily_limit})")
            return False

        # Kaydet
        self._counters[action].append(now)
        return True

    def get_remaining(self, action: str) -> dict:
        """Kalan kullanım hakkını döndürür."""
        now = datetime.now()
        limits = self.DEFAULT_LIMITS.get(action, {"per_hour": 100, "per_day": 500})

        cutoff_hour = now - timedelta(hours=1)
        cutoff_day = now - timedelta(days=1)

        entries = [t for t in self._counters.get(action, []) if t > cutoff_day]
        hourly = sum(1 for t in entries if t > cutoff_hour)

        return {
            "hourly_used": hourly,
            "hourly_limit": limits.get("per_hour", 100),
            "hourly_remaining": max(0, limits.get("per_hour", 100) - hourly),
            "daily_used": len(entries),
            "daily_limit": limits.get("per_day", 500),
            "daily_remaining": max(0, limits.get("per_day", 500) - len(entries)),
        }

    def get_all_stats(self) -> dict:
        """Tüm aksiyonların durumunu döndürür."""
        return {action: self.get_remaining(action) for action in self.DEFAULT_LIMITS}

    def reset(self, action: str = None):
        """Sayaçları sıfırlar."""
        if action:
            self._counters[action] = []
        else:
            self._counters.clear()
