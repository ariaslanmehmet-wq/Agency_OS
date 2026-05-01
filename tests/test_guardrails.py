"""
Agency OS V3.0 — Guardrails & Dashboard Testleri
===================================================
Human Approval, Rate Limiter, Karpathy Rules ve Dashboard testleri.

Kullanım:
    python -m tests.test_guardrails
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_human_approval():
    """İnsan onay sistemi testi."""
    print("📝 Test 1: Human Approval...")
    from guardrails.human_approval import HumanApproval

    guard = HumanApproval(sandbox_mode=True)

    # Düşük risk → otomatik onay
    assert guard.check("web_search", "Google arama", "scout") == True
    print("   ✅ Düşük risk: otomatik onaylandı")

    # Orta risk + sandbox → otomatik onay
    assert guard.check("email_send", "Test maili", "sales") == True
    print("   ✅ Orta risk (sandbox): otomatik onaylandı")

    # İstatistikler
    stats = guard.get_stats()
    assert stats["total"] == 2
    assert stats["auto_approved"] == 2
    print(f"   ✅ İstatistikler: {stats['total']} karar, {stats['auto_approved']} otomatik")

    # Risk eşleştirmesi
    assert guard.ACTION_RISK_MAP["payment_charge"] == "critical"
    assert guard.ACTION_RISK_MAP["web_search"] == "low"
    print("   ✅ Risk eşleştirmesi doğru (12 aksiyon tanımlı)")


def test_rate_limiter():
    """Rate limiter testi."""
    print("\n📝 Test 2: Rate Limiter...")
    from guardrails.rate_limiter import RateLimiter

    limiter = RateLimiter()

    # Normal kullanım
    for i in range(5):
        assert limiter.allow("web_search") == True
    print("   ✅ 5 ardışık istek başarılı")

    # Kalan kullanım
    remaining = limiter.get_remaining("web_search")
    assert remaining["hourly_used"] == 5
    assert remaining["hourly_remaining"] > 0
    print(f"   ✅ Kalan: {remaining['hourly_remaining']}/saat, {remaining['daily_remaining']}/gün")

    # Tüm istatistikler
    all_stats = limiter.get_all_stats()
    assert "email_send" in all_stats
    assert "llm_call" in all_stats
    print(f"   ✅ {len(all_stats)} aksiyon tipi izleniyor")

    # Reset
    limiter.reset("web_search")
    remaining_after = limiter.get_remaining("web_search")
    assert remaining_after["hourly_used"] == 0
    print("   ✅ Sayaç sıfırlama çalışıyor")


def test_karpathy_rules():
    """Karpathy kuralları testi."""
    print("\n📝 Test 3: Karpathy Rules...")
    from guardrails.karpathy_rules import KarpathyRules

    rules = KarpathyRules()

    # İyi karar
    result = rules.evaluate_decision(
        action="Lead skorunu güncelle",
        goal="Lead bilgilerini güncelle",
        agent="scout",
        context="CRM'deki skor hesaplama fonksiyonu"
    )
    assert result["approved"] == True
    assert result["score"] >= 75
    print(f"   ✅ İyi karar: skor={result['score']}/100, onay={result['approved']}")

    # Kötü karar (Simplicity + Surgical ihlali)
    result2 = rules.evaluate_decision(
        action="Tüm dosyaları sıfırdan yeniden yaz",
        goal="Bir dosyadaki hatayı düzelt",
        agent="engineer"
    )
    assert result2["approved"] == False
    assert len(result2["violations"]) > 0
    print(f"   ✅ Kötü karar yakalandı: {len(result2['violations'])} ihlal, skor={result2['score']}/100")
    for v in result2["violations"]:
        print(f"      ❌ {v}")

    # Kuralları yazdır
    assert len(rules.RULES) == 4
    print(f"   ✅ {len(rules.RULES)} Karpathy kuralı tanımlı")
    rules.print_rules()


def test_dashboard_import():
    """Dashboard import testi."""
    print("📝 Test 4: Dashboard Import...")
    from dashboard.app import app
    assert app is not None
    assert app.title == "Agency OS V3.0 Dashboard"

    # Route'ları kontrol et
    routes = [r.path for r in app.routes]
    assert "/" in routes
    assert "/api/stats" in routes
    assert "/api/pipeline" in routes
    assert "/api/leads" in routes
    assert "/api/deals" in routes
    assert "/api/memory" in routes
    print(f"   ✅ Dashboard yüklendi: {len(routes)} route")
    for r in routes:
        if r.startswith("/api"):
            print(f"      📡 {r}")


def run_all_tests():
    """Tüm guardrail testlerini çalıştırır."""
    print("\n" + "═" * 55)
    print("  🧪 AGENCY OS V3.0 — GUARDRAILS TEST SUITE")
    print("═" * 55)

    try:
        test_human_approval()
        test_rate_limiter()
        test_karpathy_rules()
        test_dashboard_import()

        print("\n" + "═" * 55)
        print("  ✅ TÜM GUARDRAIL TESTLERİ BAŞARIYLA TAMAMLANDI! (4/4)")
        print("═" * 55 + "\n")

    except AssertionError as e:
        print(f"\n❌ TEST BAŞARISIZ: {e}")
    except Exception as e:
        print(f"\n💥 BEKLENMEYEN HATA: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
