"""
Agency OS V3.0 — İnsan Onay Sistemi (Human-in-the-Loop)
==========================================================
Kritik aksiyonlar (ödeme, e-posta gönderimi, proje teslimi)
için insan onayı gerektiren güvenlik katmanı.
"""

from datetime import datetime
from typing import Optional


class ApprovalRequest:
    """Onay talebi modeli."""

    def __init__(
        self,
        action: str,
        description: str,
        agent: str,
        risk_level: str = "medium",
        metadata: dict = None
    ):
        self.id = f"approval_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        self.action = action
        self.description = description
        self.agent = agent
        self.risk_level = risk_level  # low, medium, high, critical
        self.metadata = metadata or {}
        self.status = "pending"  # pending, approved, rejected
        self.created_at = datetime.now()
        self.decided_at = None
        self.decided_by = None


class HumanApproval:
    """
    İnsan onay sistemi.
    
    Kullanım:
        guard = HumanApproval()
        
        # Otomatik onay (düşük risk)
        if guard.check("email_send", "Test maili gönder", "sales"):
            send_email(...)
            
        # Manuel onay gerektirir (yüksek risk)
        if guard.check("payment_link", "₺5000 ödeme linki", "sales"):
            create_payment(...)
    """

    # Risk seviyeleri ve otomatik onay kuralları
    AUTO_APPROVE = {
        "low": True,     # Otomatik onay
        "medium": False,  # Sandbox modunda otomatik, production'da onay iste
        "high": False,    # Her zaman onay iste
        "critical": False # Kesinlikle onay iste
    }

    # Aksiyon → Risk seviyesi eşleştirmesi
    ACTION_RISK_MAP = {
        "web_search": "low",
        "web_scrape": "low",
        "crm_read": "low",
        "crm_write": "low",
        "crm_delete": "medium",
        "email_send": "medium",
        "email_send_batch": "high",
        "payment_link": "high",
        "payment_charge": "critical",
        "code_execute": "medium",
        "git_push": "high",
        "project_deploy": "critical",
        "file_delete": "high",
    }

    def __init__(self, sandbox_mode: bool = True):
        self.sandbox_mode = sandbox_mode
        self._pending: list[ApprovalRequest] = []
        self._history: list[ApprovalRequest] = []

    def check(
        self,
        action: str,
        description: str,
        agent: str,
        metadata: dict = None,
        force_ask: bool = False
    ) -> bool:
        """
        Aksiyon için onay kontrolü yapar.
        
        Returns:
            bool: True = onaylandı/otomatik geçti, False = reddedildi
        """
        risk_level = self.ACTION_RISK_MAP.get(action, "medium")
        request = ApprovalRequest(action, description, agent, risk_level, metadata)

        # Sandbox modunda medium'a kadar otomatik onayla
        if self.sandbox_mode and risk_level in ("low", "medium") and not force_ask:
            request.status = "approved"
            request.decided_by = "auto_sandbox"
            request.decided_at = datetime.now()
            self._history.append(request)
            return True

        # Düşük risk → otomatik onay
        if self.AUTO_APPROVE.get(risk_level, False) and not force_ask:
            request.status = "approved"
            request.decided_by = "auto"
            request.decided_at = datetime.now()
            self._history.append(request)
            return True

        # Onay iste
        return self._ask_human(request)

    def _ask_human(self, request: ApprovalRequest) -> bool:
        """Terminal'den insan onayı ister."""
        risk_colors = {
            "low": "🟢", "medium": "🟡", "high": "🟠", "critical": "🔴"
        }
        icon = risk_colors.get(request.risk_level, "⚪")

        print(f"\n{'═' * 50}")
        print(f"  {icon} ONAY GEREKLİ — {request.risk_level.upper()}")
        print(f"{'═' * 50}")
        print(f"  Ajan:     {request.agent}")
        print(f"  Aksiyon:  {request.action}")
        print(f"  Detay:    {request.description}")
        if request.metadata:
            for k, v in request.metadata.items():
                print(f"  {k}: {v}")
        print(f"{'─' * 50}")

        choice = input("  Onayla? (e/h) > ").strip().lower()
        approved = choice in ("e", "evet", "y", "yes")

        request.status = "approved" if approved else "rejected"
        request.decided_by = "human"
        request.decided_at = datetime.now()
        self._history.append(request)

        status = "✅ Onaylandı" if approved else "❌ Reddedildi"
        print(f"  {status}\n")

        return approved

    def get_history(self, limit: int = 20) -> list:
        """Onay geçmişini döndürür."""
        return [
            {
                "id": r.id,
                "action": r.action,
                "agent": r.agent,
                "risk": r.risk_level,
                "status": r.status,
                "decided_by": r.decided_by,
                "created_at": r.created_at.isoformat(),
            }
            for r in self._history[-limit:]
        ]

    def get_stats(self) -> dict:
        """Onay istatistikleri."""
        total = len(self._history)
        approved = sum(1 for r in self._history if r.status == "approved")
        rejected = sum(1 for r in self._history if r.status == "rejected")
        auto = sum(1 for r in self._history if r.decided_by in ("auto", "auto_sandbox"))
        return {
            "total": total,
            "approved": approved,
            "rejected": rejected,
            "auto_approved": auto,
            "human_decided": total - auto,
        }
