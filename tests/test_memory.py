"""
Agency OS V3.0 — Hafıza (Memory) Testleri
============================================
ChromaDB, RAG Engine ve Session Memory doğrulama testleri.

Kullanım:
    python -m tests.test_memory
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory.vector_store import VectorStore
from memory.rag_engine import RAGEngine
from memory.session_memory import SessionMemory


def test_vector_store_init():
    """ChromaDB başlatma testi."""
    print("📝 Test 1: ChromaDB başlatma...")
    store = VectorStore()
    stats = store.get_stats()
    assert "session_memory" in stats
    assert "knowledge_base" in stats
    assert "strategy_log" in stats
    print(f"   ✅ 3 koleksiyon başlatıldı: {list(stats.keys())[:3]}")
    return store


def test_add_and_search(store: VectorStore):
    """Belge ekleme ve arama testi."""
    print("\n📝 Test 2: Belge ekleme ve semantik arama...")

    # Temizle (testler arası çakışma önle)
    store.clear_collection("knowledge_base")

    # Belgeler ekle
    store.add_memory(
        "knowledge_base",
        "Veteriner klinikleri için mobil uygulama geliştirme rehberi. "
        "Randevu sistemi, aşı takvimi ve hasta takibi en önemli özelliklerdir.",
        {"sector": "veteriner", "tags": "rehber"}
    )
    store.add_memory(
        "knowledge_base",
        "Restoran ve kafe işletmeleri için dijital menü uygulaması. "
        "QR kod ile menü görüntüleme ve online sipariş alma özelliği.",
        {"sector": "restoran", "tags": "rehber"}
    )
    store.add_memory(
        "knowledge_base",
        "Spor salonu üyelik yönetim sistemi. Üye kaydı, ödeme takibi "
        "ve antrenman programı planlama modülleri.",
        {"sector": "spor_salonu", "tags": "rehber"}
    )

    stats = store.get_stats()
    assert stats["knowledge_base"] == 3
    print(f"   ✅ 3 belge eklendi (knowledge_base: {stats['knowledge_base']})")

    # Semantik arama
    results = store.search("veteriner randevu sistemi", "knowledge_base", n_results=2)
    assert len(results) > 0
    assert "veteriner" in results[0]["text"].lower()
    print(f"   ✅ Semantik arama çalışıyor: '{results[0]['text'][:60]}...'")

    # Farklı sorgu
    results2 = store.search("restoran menü", "knowledge_base", n_results=1)
    assert len(results2) > 0
    assert "restoran" in results2[0]["text"].lower() or "menü" in results2[0]["text"].lower()
    print(f"   ✅ Farklı sorgu doğru sonuç döndürdü: '{results2[0]['text'][:60]}...'")


def test_batch_add(store: VectorStore):
    """Toplu ekleme testi."""
    print("\n📝 Test 3: Toplu belge ekleme...")

    store.clear_collection("strategy_log")

    texts = [
        "Bugün 5 veteriner kliniğine mail attık, 2'si açtı.",
        "Soğuk e-posta açılma oranı %40 — hedefin üzerinde.",
        "Konu satırı 'size özel demo' en iyi performansı gösterdi.",
    ]
    metadatas = [
        {"type": "daily_report", "date": "2026-04-28"},
        {"type": "metric", "date": "2026-04-29"},
        {"type": "insight", "date": "2026-04-30"},
    ]

    count = store.add_batch("strategy_log", texts, metadatas)
    assert count == 3
    print(f"   ✅ {count} belge toplu eklendi (strategy_log)")

    stats = store.get_stats()
    assert stats["strategy_log"] == 3
    print(f"   ✅ Koleksiyon sayısı doğrulandı: {stats['strategy_log']}")


def test_rag_engine():
    """RAG motoru testi."""
    print("\n📝 Test 4: RAG Motoru...")
    rag = RAGEngine()

    # Başlangıç playbook'larını yükle
    loaded = rag.load_initial_playbooks()
    assert loaded >= 4
    print(f"   ✅ {loaded} başlangıç belgesi yüklendi")

    # Bağlam çekme
    context = rag.get_context("veteriner kliniği satış stratejisi")
    assert len(context) > 0
    assert "veteriner" in context.lower()
    print(f"   ✅ Bağlam çekildi ({len(context)} karakter)")

    # Augmented prompt
    prompt = rag.build_augmented_prompt(
        user_query="Bandırma'daki bir veterinere nasıl yaklaşmalıyım?",
        system_instruction="Sen profesyonel bir satış danışmanısın.",
        include_knowledge=True,
        include_sessions=False,
    )
    assert "Bilgi Bankası" in prompt
    assert "Bandırma" in prompt
    print(f"   ✅ Augmented prompt oluşturuldu ({len(prompt)} karakter)")
    print(f"   📝 Prompt önizleme: {prompt[:120]}...")


def test_session_memory():
    """Oturum hafızası testi."""
    print("\n📝 Test 5: Session Memory (Wrap-up)...")
    session = SessionMemory()

    # Oturum başlat
    session.start("Test Oturumu — Veteriner Tarama", {"sector": "veteriner", "location": "bandırma"})
    print("   ✅ Oturum başlatıldı")

    # Notlar ekle
    session.add_note("Bandırma'da 4 veteriner kliniği bulundu", agent="scout")
    session.add_note("Pati Vet — yüksek potansiyel (skor: 95)", agent="scout")
    session.add_note("info@pativet.com adresine ilk temas maili gönderildi", agent="sales")
    print("   ✅ 3 not eklendi")

    # Wrap-up
    result = session.wrapup(custom_summary="İlk tarama başarılı. Yarın takip maili gönderilecek.")
    assert result["success"]
    assert result["notes_count"] == 4  # 3 manual + 1 context
    print(f"   ✅ Wrap-up tamamlandı: {result['session_id']}")

    # Hatırlama (recall)
    recalled = session.recall("veteriner tarama bandırma")
    assert "veteriner" in recalled.lower() or "Hafızadan" in recalled
    print(f"   ✅ Hafızadan hatırlama çalışıyor ({len(recalled)} karakter)")


def test_memory_status():
    """Hafıza durumu testi."""
    print("\n📝 Test 6: Hafıza Durumu...")
    store = VectorStore()
    stats = store.get_stats()

    assert stats["total"] > 0
    print(f"   ✅ Toplam hafıza: {stats['total']} belge")
    for name, count in stats.items():
        if name != "total":
            print(f"      {name}: {count}")

    store.print_status()


def run_all_tests():
    """Tüm hafıza testlerini çalıştırır."""
    print("\n" + "═" * 55)
    print("  🧪 AGENCY OS V3.0 — MEMORY TEST SUITE")
    print("═" * 55)

    try:
        store = test_vector_store_init()
        test_add_and_search(store)
        test_batch_add(store)
        test_rag_engine()
        test_session_memory()
        test_memory_status()

        print("\n" + "═" * 55)
        print("  ✅ TÜM HAFIZA TESTLERİ BAŞARIYLA TAMAMLANDI! (6/6)")
        print("═" * 55 + "\n")

    except AssertionError as e:
        print(f"\n❌ TEST BAŞARISIZ: {e}")
    except Exception as e:
        print(f"\n💥 BEKLENMEYEN HATA: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
