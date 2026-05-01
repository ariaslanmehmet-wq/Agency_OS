"""
Agency OS V3.0 — Ajan Sistemi Testleri
=========================================
Message Bus, Agent Registry ve Orkestratör doğrulama testleri.
(Not: LLM çağrıları test edilmez, sadece yapısal doğrulama yapılır.)

Kullanım:
    python -m tests.test_agents
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.message_bus import MessageBus, Message
from core.agent_registry import AgentRegistry


def test_message_bus():
    """Message Bus testleri."""
    print("📝 Test 1: Message Bus...")
    bus = MessageBus()

    # Ajan kaydı
    bus.register_agent("ceo")
    bus.register_agent("scout")
    bus.register_agent("sales")
    bus.register_agent("engineer")
    stats = bus.get_stats()
    assert len(stats["registered_agents"]) == 4
    print(f"   ✅ 4 ajan kaydedildi: {stats['registered_agents']}")

    # Mesaj gönderme
    msg1 = Message("ceo", "scout", "task", "Bandırma veteriner tara")
    msg_id = bus.send(msg1)
    assert msg_id is not None
    print(f"   ✅ Mesaj gönderildi: {msg_id}")

    msg2 = Message("ceo", "sales", "task", "Lead #1 için outreach gönder", priority=1)
    bus.send(msg2)

    msg3 = Message("scout", "ceo", "result", "3 lead bulundu")
    bus.send(msg3)

    # Mesaj okuma
    scout_msgs = bus.get_messages("scout")
    assert len(scout_msgs) == 1
    assert scout_msgs[0].content == "Bandırma veteriner tara"
    print(f"   ✅ Scout mesajı okundu: '{scout_msgs[0].content}'")

    # Broadcast
    bus.broadcast("ceo", "status", "Sistem durumu: Normal", exclude=["engineer"])
    scout_status = bus.get_messages("scout")
    assert len(scout_status) == 1
    print(f"   ✅ Broadcast çalıştı (engineer hariç)")

    # Geçmiş
    history = bus.get_history()
    assert len(history) >= 3
    print(f"   ✅ Mesaj geçmişi: {len(history)} mesaj")

    # İstatistik
    bus.print_status()
    return bus


def test_agent_registry():
    """Agent Registry testleri."""
    print("\n📝 Test 2: Agent Registry...")
    registry = AgentRegistry()

    # Mock ajanlar (gerçek ajan oluşturmak LLM gerektirir)
    class MockAgent:
        def __init__(self, name):
            self.name = name

    registry.register("ceo", MockAgent("ceo"), {
        "description": "Orkestratör",
        "skills": ["web_search", "delegation"]
    })
    registry.register("scout", MockAgent("scout"), {
        "description": "Keşif ajanı",
        "skills": ["web_search", "web_scraper", "contact_extractor"]
    })
    registry.register("sales", MockAgent("sales"), {
        "description": "Satış ajanı",
        "skills": ["email_sender", "payment_ops"]
    })
    registry.register("engineer", MockAgent("engineer"), {
        "description": "Mühendis ajanı",
        "skills": ["file_ops", "terminal_ops", "git_ops"]
    })

    # Liste
    agents = registry.list_agents()
    assert len(agents) == 4
    print(f"   ✅ 4 ajan kaydedildi: {agents}")

    # Get
    ceo = registry.get("ceo")
    assert ceo is not None
    assert ceo.name == "ceo"
    print(f"   ✅ Ajan alındı: {ceo.name}")

    # Metadata
    meta = registry.get_metadata("scout")
    assert meta["description"] == "Keşif ajanı"
    assert len(meta["skills"]) == 3
    print(f"   ✅ Metadata doğru: {meta['description']} ({len(meta['skills'])} skill)")

    # Kayıt kontrolü
    assert registry.is_registered("ceo")
    assert not registry.is_registered("nonexistent")
    print(f"   ✅ Kayıt kontrolü çalışıyor")

    # Status
    registry.print_status()
    return registry


def test_message_priority():
    """Mesaj önceliklendirme testi."""
    print("\n📝 Test 3: Mesaj Önceliklendirme...")
    bus = MessageBus()
    bus.register_agent("ceo")
    bus.register_agent("scout")

    # Farklı önceliklerle mesaj gönder
    bus.send(Message("ceo", "scout", "task", "Düşük öncelik", priority=10))
    bus.send(Message("ceo", "scout", "task", "Yüksek öncelik", priority=1))
    bus.send(Message("ceo", "scout", "task", "Orta öncelik", priority=5))

    msgs = bus.get_messages("scout")
    assert msgs[0].priority == 1  # En yüksek öncelik ilk sırada
    print(f"   ✅ Öncelik sıralaması doğru: {[m.priority for m in msgs]}")
    print(f"   ✅ İlk mesaj: '{msgs[0].content}'")


def test_handler_subscription():
    """Handler abone olma testi."""
    print("\n📝 Test 4: Handler Subscription...")
    bus = MessageBus()
    bus.register_agent("scout")

    received = []

    def scout_handler(msg):
        received.append(msg.content)

    bus.subscribe("scout", scout_handler)
    bus.send(Message("ceo", "scout", "task", "Test görevi"))

    assert len(received) == 1
    assert received[0] == "Test görevi"
    print(f"   ✅ Handler çalıştı: '{received[0]}'")


def test_agent_imports():
    """Ajan dosyalarının import edilebilirliğini test eder."""
    print("\n📝 Test 5: Ajan Modüllerinin Import Kontrolü...")

    # Scout
    from agents.scout_agent import ScoutAgent
    assert ScoutAgent is not None
    assert len(ScoutAgent.SKILLS) == 4
    print(f"   ✅ ScoutAgent yüklendi ({len(ScoutAgent.SKILLS)} skill)")

    # Sales
    from agents.sales_agent import SalesAgent
    assert SalesAgent is not None
    assert len(SalesAgent.SKILLS) == 3
    print(f"   ✅ SalesAgent yüklendi ({len(SalesAgent.SKILLS)} skill)")

    # Engineer
    from agents.engineer_agent import EngineerAgent
    assert EngineerAgent is not None
    assert len(EngineerAgent.SKILLS) == 6
    print(f"   ✅ EngineerAgent yüklendi ({len(EngineerAgent.SKILLS)} skill)")

    # CEO
    from agents.ceo_agent import CEOAgent
    assert CEOAgent is not None
    print(f"   ✅ CEOAgent yüklendi")

    # Orchestrator
    from core.orchestrator import Orchestrator
    assert Orchestrator is not None
    print(f"   ✅ Orchestrator yüklendi")


def run_all_tests():
    """Tüm ajan testlerini çalıştırır."""
    print("\n" + "═" * 55)
    print("  🧪 AGENCY OS V3.0 — AGENT SYSTEM TEST SUITE")
    print("═" * 55)

    try:
        test_message_bus()
        test_agent_registry()
        test_message_priority()
        test_handler_subscription()
        test_agent_imports()

        print("\n" + "═" * 55)
        print("  ✅ TÜM AJAN TESTLERİ BAŞARIYLA TAMAMLANDI! (5/5)")
        print("═" * 55 + "\n")

    except AssertionError as e:
        print(f"\n❌ TEST BAŞARISIZ: {e}")
    except Exception as e:
        print(f"\n💥 BEKLENMEYEN HATA: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
