"""
Agency OS V3.0 — Karpathy Kuralları Motoru
=============================================
Andrej Karpathy'nin ajan davranış kurallarını uygular:
1. Think Before Coding — Planla, sonra yap
2. Simplicity First — En basit çözümü seç
3. Surgical Change — Minimum değişiklik yap
4. Goal Driven — Hedefe odaklan

Bu modül, ajanların karar alma süreçlerini denetler.
"""

from datetime import datetime
from memory.rag_engine import RAGEngine


class KarpathyRules:
    """
    Karpathy kuralları denetçisi.
    
    Kullanım:
        rules = KarpathyRules()
        
        # Karar öncesi kontrol
        decision = rules.evaluate_decision(
            action="Tüm CRM'yi yeniden yaz",
            goal="Lead bilgilerini güncelle",
            agent="engineer"
        )
        # decision.approved = False (Kural 2 ve 3 ihlali)
    """

    RULES = {
        "think_before_coding": {
            "name": "Think Before Coding",
            "description": "Herhangi bir aksiyon almadan önce planla ve doğrula.",
            "check": "Varsayımları listedin mi? Planı bir cümleyle özetleyebilir misin?"
        },
        "simplicity_first": {
            "name": "Simplicity First",
            "description": "Her zaman en basit çözümü seç.",
            "check": "Bunu daha basit yapabilir misin? En az maliyetli yol bu mu?"
        },
        "surgical_change": {
            "name": "Surgical Change",
            "description": "Tüm sistemi baştan yazma, sadece sorunlu yeri değiştir.",
            "check": "Değişiklik kapsamını minimize ettin mi?"
        },
        "goal_driven": {
            "name": "Goal Driven",
            "description": "Her aksiyonun nihai hedefe katkısını sorgula.",
            "check": "Bu aksiyon beni hedefe yaklaştırıyor mu?"
        }
    }

    def __init__(self):
        self._evaluations = []

    def evaluate_decision(
        self,
        action: str,
        goal: str,
        agent: str,
        context: str = ""
    ) -> dict:
        """
        Kararı Karpathy kurallarına göre değerlendirir.
        
        Returns:
            dict: {approved, score, violations, suggestions}
        """
        violations = []
        suggestions = []
        score = 100  # Başlangıç skoru

        # Kural 1: Think Before Coding
        if not context and not goal:
            violations.append("think_before_coding")
            suggestions.append("Aksiyondan önce hedef ve bağlam tanımlanmalı.")
            score -= 25

        # Kural 2: Simplicity First
        complexity_keywords = ["tüm", "hepsini", "sıfırdan", "komple", "tamamen yeniden"]
        if any(kw in action.lower() for kw in complexity_keywords):
            violations.append("simplicity_first")
            suggestions.append(f"'{action}' karmaşık görünüyor. Daha basit bir yaklaşım var mı?")
            score -= 25

        # Kural 3: Surgical Change
        broad_keywords = ["tüm dosyaları", "her şeyi", "sistemi yeniden", "tüm tabloları"]
        if any(kw in action.lower() for kw in broad_keywords):
            violations.append("surgical_change")
            suggestions.append("Değişiklik kapsamını daraltın. Sadece gerekli yeri değiştirin.")
            score -= 25

        # Kural 4: Goal Driven
        if goal and action and not any(
            word in action.lower() for word in goal.lower().split()[:3]
        ):
            # Basit hedef-aksiyon uyumu kontrolü
            suggestions.append(f"Aksiyon '{action}' hedef '{goal}' ile uyumlu mu kontrol edin.")
            score -= 10

        approved = len(violations) == 0
        result = {
            "approved": approved,
            "score": max(0, score),
            "violations": violations,
            "suggestions": suggestions,
            "action": action,
            "goal": goal,
            "agent": agent,
            "timestamp": datetime.now().isoformat(),
        }

        self._evaluations.append(result)

        if not approved:
            print(f"\n⚠️ [Karpathy] Karar değerlendirmesi: {score}/100")
            for v in violations:
                rule = self.RULES[v]
                print(f"   ❌ {rule['name']}: {rule['check']}")
            for s in suggestions:
                print(f"   💡 {s}")
            print()

        return result

    def get_history(self, limit: int = 20) -> list:
        """Değerlendirme geçmişi."""
        return self._evaluations[-limit:]

    def print_rules(self):
        """Karpathy kurallarını yazdırır."""
        print("\n╔══════════════════════════════════════════════╗")
        print("║  🧠 KARPATHY KURALLARI                       ║")
        print("╠══════════════════════════════════════════════╣")
        for key, rule in self.RULES.items():
            print(f"║  📌 {rule['name']:<20}                    ║")
            print(f"║     {rule['description'][:40]:<40}  ║")
        print("╚══════════════════════════════════════════════╝\n")
