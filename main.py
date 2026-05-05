"""
🚀 Agency OS V3.0 — Ana Giriş Noktası
========================================
Yapay Zeka Ajansı İşletim Sistemi.

Kullanım:
    python main.py                      → İnteraktif mod (menü)
    python main.py --scan               → Otomatik lead tarama
    python main.py --dashboard          → Web dashboard başlat
    python main.py --status             → Sistem durumu göster
    python main.py --test-crm           → CRM testlerini çalıştır
    python main.py --test-memory        → Hafıza testlerini çalıştır
    python main.py --test-agents        → Ajan testlerini çalıştır
    python main.py --briefing           → Sabah brifing'i
"""

import sys
from config.settings import Settings


def show_banner():
    """Agency OS başlangıç banner'ı."""
    print("""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║    🚀  AGENCY OS — ULTIMATE V3.0                     ║
║    ═══════════════════════════════                    ║
║    Yapay Zeka Ajansı İşletim Sistemi                 ║
║                                                      ║
║    🎩 CEO (Jarvis)  │  🔍 Scout  │  📞 Sales        ║
║    ⚙️ Engineer      │  🧬 Memory │  📋 CRM          ║
║    📊 Accountant    │  🛡️ QA Agent│  📈 Growth       ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
    """)


def show_menu():
    """Ana menü."""
    print("═══════════════════════════════════════")
    print("  Komutlar:")
    print("  ─────────────────────────────────────")
    print("  [1] 🔍 Lead Tarama (Scout Agent)")
    print("  [2] 📞 Satış Döngüsü (Sales Agent)")
    print("  [3] ⚙️  Kod Fabrikası (Engineer Agent)")
    print("  [4] 📋 CRM Paneli")
    print("  [5] 🧬 Hafıza Durumu")
    print("  [6] ⚡ Sistem Durumu")
    print("  [7] 🔄 Wrap-up (Oturum Kaydet)")
    print("  [8] 📊 Pipeline Raporu")
    print("  [9] 🧪 CRM Testleri")
    print("  [10] 🧪 Hafıza Testleri")
    print("  [11] 🧪 Ajan Testleri")
    print("  [12] 📊 Finans Paneli")
    print("  [13] 🛡️ Kalite & Güvenlik")
    print("  [14] 📈 Büyüme & İstihbarat")
    print("  [0] 🚪 Çıkış")
    print("═══════════════════════════════════════")


def handle_status():
    """Sistem durumunu gösterir."""
    Settings.print_status()


def handle_crm_panel():
    """CRM Dashboard'u gösterir."""
    from crm.crm_manager import CRMManager
    crm = CRMManager()
    crm.print_dashboard()

    # Alt menü
    print("  CRM Komutları:")
    print("  ─────────────────────────────────────")
    print("  [a] Tüm lead'leri listele")
    print("  [b] Yeni lead ekle (manuel)")
    print("  [c] Lead ara (sektör/lokasyon)")
    print("  [d] Pipeline özeti")
    print("  [r] Ana menüye dön")
    print()

    sub = input("  CRM > ").strip().lower()

    if sub == "a":
        leads = crm.get_all_leads(limit=20)
        if not leads:
            print("\n   📭 Henüz lead yok. Lead tarama (1) ile başlayın.\n")
        else:
            print(f"\n   📋 Toplam {len(leads)} lead:\n")
            for lead in leads:
                score_bar = "★" * (lead["potential_score"] // 20) + "☆" * (5 - lead["potential_score"] // 20)
                print(f"   #{lead['id']:>3} │ {lead['business_name'][:28]:<28} │ "
                      f"{lead['sector']:<12} │ {lead['location']:<10} │ {score_bar} ({lead['potential_score']})")
            print()

    elif sub == "b":
        name = input("   İşletme adı: ").strip()
        sector = input(f"   Sektör (varsayılan: {Settings.DEFAULT_SECTOR}): ").strip() or Settings.DEFAULT_SECTOR
        location = input(f"   Lokasyon (varsayılan: {Settings.DEFAULT_LOCATION}): ").strip() or Settings.DEFAULT_LOCATION
        website = input("   Website (opsiyonel): ").strip()

        if name:
            lead_id = crm.add_lead(
                business_name=name,
                sector=sector,
                location=location,
                website=website,
                source="manual"
            )
            print(f"\n   ✅ Lead #{lead_id} eklendi!\n")
        else:
            print("\n   ❌ İşletme adı boş bırakılamaz.\n")

    elif sub == "c":
        sector = input(f"   Sektör (boş = hepsi): ").strip() or None
        location = input(f"   Lokasyon (boş = hepsi): ").strip() or None
        leads = crm.get_all_leads(sector=sector, location=location, limit=20)
        print(f"\n   📋 {len(leads)} sonuç bulundu:\n")
        for lead in leads:
            print(f"   #{lead['id']:>3} │ {lead['business_name'][:28]:<28} │ "
                  f"⭐ {lead['potential_score']}")
        print()

    elif sub == "d":
        summary = crm.get_pipeline_summary()
        print("\n   📊 Pipeline Özeti:\n")
        stage_emojis = {
            "new": "🆕", "contacted": "📞", "responded": "💬",
            "meeting": "🤝", "proposal": "📄", "negotiation": "🔄",
            "converted": "✅", "delivered": "📦", "lost": "❌"
        }
        for stage, data in summary.items():
            emoji = stage_emojis.get(stage, "•")
            print(f"   {emoji} {stage:<14} {data['count']:>3} deal  ₺{data['value']:>10,.0f}")
        print()


def handle_pipeline_report():
    """Pipeline takip raporunu gösterir."""
    from crm.pipeline import PipelineManager
    pipeline = PipelineManager()
    pipeline.print_follow_up_report()


def handle_crm_tests():
    """CRM testlerini çalıştırır."""
    from tests.test_crm import run_all_tests
    run_all_tests()


def handle_memory_status():
    """Hafıza durumunu gösterir."""
    from memory.vector_store import VectorStore
    store = VectorStore()
    store.print_status()


def handle_wrapup():
    """Oturum wrap-up işlemi."""
    from memory.session_memory import SessionMemory
    session = SessionMemory()
    
    title = input("   Oturum başlığı (boş = Genel): ").strip() or "Genel Oturum"
    session.start(title)
    
    print("   Not ekleyin (bitirmek için boş satır):")
    while True:
        note = input("   📝 > ").strip()
        if not note:
            break
        session.add_note(note, agent="user")
    
    summary = input("   Özet (opsiyonel): ").strip() or None
    session.wrapup(custom_summary=summary)


def handle_memory_tests():
    """Hafıza testlerini çalıştırır."""
    from tests.test_memory import run_all_tests
    run_all_tests()


def handle_agent_tests():
    """Ajan testlerini çalıştırır."""
    from tests.test_agents import run_all_tests
    run_all_tests()


def get_orchestrator():
    """Orkestratörü başlatır (lazy init)."""
    from core.orchestrator import Orchestrator
    return Orchestrator()


def main():
    """Ana giriş noktası."""
    show_banner()

    # Komut satırı argümanları
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == "--status":
            handle_status()
            return
        elif arg == "--dashboard":
            print("🖥️  Dashboard başlatılıyor...")
            print("   → http://localhost:8000")
            import uvicorn
            from dashboard.app import app
            uvicorn.run(app, host="127.0.0.1", port=8000)
            return
        elif arg == "--scan":
            print("🔍 Otomatik lead tarama başlatılıyor...")
            print("   ⚠️  Otonom tarama henüz geliştirme aşamasında (Faz 5)")
            return
        elif arg == "--test-crm":
            handle_crm_tests()
            return
        elif arg == "--test-memory":
            handle_memory_tests()
            return
        elif arg == "--test-agents":
            handle_agent_tests()
            return
        elif arg == "--briefing":
            orch = get_orchestrator()
            orch.morning_briefing()
            return

    # İnteraktif mod
    handle_status()

    while True:
        show_menu()
        choice = input("\n  Seçiminiz > ").strip()

        if choice == "0":
            print("\n👋 Agency OS kapatılıyor. Görüşmek üzere!\n")
            break
        elif choice == "1":
            print("\n🔍 Scout Agent — Lead Tarama")
            sector = input("   Sektör (varsayılan: veteriner) > ").strip() or Settings.DEFAULT_SECTOR
            location = input("   Lokasyon (varsayılan: bandırma) > ").strip() or Settings.DEFAULT_LOCATION
            confirm = input(f"   🚀 '{location}/{sector}' taraması başlatılsın mı? (e/h) > ").strip().lower()
            if confirm == "e":
                orch = get_orchestrator()
                orch.run_scan(sector, location)
            else:
                print("   ❌ İptal edildi.\n")
        elif choice == "2":
            print("\n📞 Sales Agent — Satış Outreach")
            lead_input = input("   Lead ID (CRM'den) > ").strip()
            if lead_input.isdigit():
                orch = get_orchestrator()
                orch.run_outreach(int(lead_input))
            else:
                print("   ❌ Geçerli bir Lead ID girin.\n")
        elif choice == "3":
            print("\n⚙️  Engineer Agent — Kod Fabrikası")
            deal_input = input("   Deal ID > ").strip()
            template = input("   Şablon (varsayılan: expo-typescript) > ").strip() or "expo-typescript"
            if deal_input.isdigit():
                orch = get_orchestrator()
                orch.run_project_setup(int(deal_input), template)
            else:
                print("   ❌ Geçerli bir Deal ID girin.\n")
        elif choice == "4":
            handle_crm_panel()
        elif choice == "5":
            handle_memory_status()
        elif choice == "6":
            handle_status()
        elif choice == "7":
            handle_wrapup()
        elif choice == "8":
            handle_pipeline_report()
        elif choice == "9":
            handle_crm_tests()
        elif choice == "10":
            handle_memory_tests()
        elif choice == "11":
            handle_agent_tests()
        elif choice == "12":
            print("\n📊 Accountant Agent — Finans Paneli")
            from skills.finance_ops import FinanceOps
            project_id = input("   Proje ID (0 = Genel) > ").strip() or "0"
            costs = FinanceOps.get_project_costs(int(project_id))
            print(f"\n   💰 Toplam API Maliyeti: ${costs:.4f}\n")
        elif choice == "13":
            print("\n🛡️ QA Agent — Kalite & Güvenlik")
            # Örnek bir dosya inceleme
            file_path = input("   İncelenecek Dosya Yolu > ").strip()
            if os.path.exists(file_path):
                from skills.code_reviewer import CodeReviewer
                with open(file_path, "r") as f:
                    code = f.read()
                report = CodeReviewer.review_code(code, file_path)
                print(f"\n📄 İnceleme Raporu:\n{report}\n")
            else:
                print("   ❌ Dosya bulunamadı.\n")
        elif choice == "14":
            print("\n📈 Growth Agent — Büyüme & İstihbarat")
            sector = input(f"   Sektör (varsayılan: {Settings.DEFAULT_SECTOR}) > ").strip() or Settings.DEFAULT_SECTOR
            url = input("   Rakip URL > ").strip()
            if url:
                from skills.competitor_scout import CompetitorScout
                report = CompetitorScout.analyze_competitor(url)
                print(f"\n📊 Rakip Analizi:\n{report}\n")
            else:
                print("   ❌ Geçerli bir URL girin.\n")
        else:
            print("\n   ❌ Geçersiz seçim, tekrar deneyin.\n")


if __name__ == "__main__":
    main()
