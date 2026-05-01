"""
Agency OS V3.0 — Ajan Kayıt Sistemi (Registry)
=================================================
Tüm ajanları merkezi bir kayıt defterinde tutar.
Orkestratör, ihtiyaca göre buradan ajan çağırır.
"""

from typing import Optional
from agents.base_agent import BaseAgent


class AgentRegistry:
    """
    Merkezi ajan kayıt sistemi.
    
    Kullanım:
        registry = AgentRegistry()
        registry.register("scout", scout_agent_instance)
        agent = registry.get("scout")
    """

    def __init__(self):
        self._agents: dict = {}
        self._metadata: dict = {}

    def register(self, name: str, agent_instance, metadata: dict = None):
        """
        Ajanı kayıt defterine ekler.
        
        Args:
            name: Ajan adı (scout, sales, engineer, ceo)
            agent_instance: CrewAI Agent veya özel sınıf instance'ı
            metadata: Ek bilgiler (skills, description vb.)
        """
        self._agents[name] = agent_instance
        self._metadata[name] = metadata or {}
        print(f"✅ [Registry] Ajan kaydedildi: {name}")

    def get(self, name: str):
        """İsimle ajan döndürür."""
        if name not in self._agents:
            print(f"❌ [Registry] Ajan bulunamadı: {name}")
            return None
        return self._agents[name]

    def get_all(self) -> dict:
        """Tüm ajanları döndürür."""
        return self._agents.copy()

    def get_metadata(self, name: str) -> dict:
        """Ajan metadata'sını döndürür."""
        return self._metadata.get(name, {})

    def list_agents(self) -> list:
        """Kayıtlı ajan isimlerini döndürür."""
        return list(self._agents.keys())

    def is_registered(self, name: str) -> bool:
        """Ajanın kayıtlı olup olmadığını kontrol eder."""
        return name in self._agents

    def unregister(self, name: str) -> bool:
        """Ajanı kayıttan siler."""
        if name in self._agents:
            del self._agents[name]
            del self._metadata[name]
            return True
        return False

    def print_status(self):
        """Kayıtlı ajanları yazdırır."""
        agent_emojis = {
            "ceo": "🎩", "scout": "🔍", "sales": "📞", "engineer": "⚙️"
        }
        print("\n╔══════════════════════════════════════════════╗")
        print("║     🤖 AJAN KAYIT DEFTERİ (Registry)         ║")
        print("╠══════════════════════════════════════════════╣")
        if not self._agents:
            print("║  Henüz kayıtlı ajan yok.                     ║")
        else:
            for name in self._agents:
                emoji = agent_emojis.get(name, "🤖")
                meta = self._metadata.get(name, {})
                desc = meta.get("description", "")[:30]
                skills_count = len(meta.get("skills", []))
                print(f"║  {emoji} {name:<12} │ {skills_count} skill │ {desc:<18} ║")
        print(f"║  ──────────────────────────────────────────  ║")
        print(f"║  Toplam: {len(self._agents)} ajan                              ║")
        print("╚══════════════════════════════════════════════╝\n")
