"""
Agency OS V3.0 — Ajan Arası Mesajlaşma Sistemi
=================================================
Tüm ajanlar arasındaki iletişimi yöneten merkezi mesaj otobüsü.
CEO, Scout, Sales ve Engineer ajanları bu sistem üzerinden haberleşir.
"""

from datetime import datetime
from typing import Callable, Optional


class Message:
    """Ajan arası mesaj modeli."""

    def __init__(
        self,
        sender: str,
        receiver: str,
        msg_type: str,
        content: str,
        metadata: dict = None,
        priority: int = 5
    ):
        self.id = f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        self.sender = sender
        self.receiver = receiver
        self.msg_type = msg_type  # task, result, error, status, question
        self.content = content
        self.metadata = metadata or {}
        self.priority = priority  # 1=en yüksek, 10=en düşük
        self.timestamp = datetime.now()
        self.status = "pending"  # pending, delivered, read, processed

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "sender": self.sender,
            "receiver": self.receiver,
            "type": self.msg_type,
            "content": self.content,
            "metadata": self.metadata,
            "priority": self.priority,
            "timestamp": self.timestamp.isoformat(),
            "status": self.status,
        }

    def __repr__(self):
        return f"[{self.sender}→{self.receiver}] ({self.msg_type}) {self.content[:60]}..."


class MessageBus:
    """
    Merkezi mesaj otobüsü.
    
    Kullanım:
        bus = MessageBus()
        bus.subscribe("scout", handler_func)
        bus.send(Message("ceo", "scout", "task", "Bandırma'daki veterinerleri tara"))
        messages = bus.get_messages("scout")
    """

    def __init__(self):
        self._queues: dict[str, list[Message]] = {}
        self._handlers: dict[str, list[Callable]] = {}
        self._history: list[Message] = []
        self._log: list[str] = []

    def register_agent(self, agent_name: str):
        """Yeni ajan için mesaj kuyruğu oluşturur."""
        if agent_name not in self._queues:
            self._queues[agent_name] = []
            self._handlers[agent_name] = []
            self._log.append(f"[MessageBus] Ajan kaydedildi: {agent_name}")

    def subscribe(self, agent_name: str, handler: Callable):
        """Ajan için mesaj işleyici (handler) ekler."""
        if agent_name not in self._handlers:
            self._handlers[agent_name] = []
        self._handlers[agent_name].append(handler)

    def send(self, message: Message) -> str:
        """Mesaj gönderir."""
        # Alıcı kuyruğuna ekle
        if message.receiver not in self._queues:
            self.register_agent(message.receiver)

        self._queues[message.receiver].append(message)
        self._history.append(message)

        log_entry = (
            f"[{message.timestamp.strftime('%H:%M:%S')}] "
            f"{message.sender} → {message.receiver}: "
            f"({message.msg_type}) {message.content[:80]}"
        )
        self._log.append(log_entry)
        print(f"   📨 {log_entry}")

        # Eğer handler varsa otomatik işle
        if message.receiver in self._handlers:
            for handler in self._handlers[message.receiver]:
                try:
                    handler(message)
                    message.status = "processed"
                except Exception as e:
                    message.status = "error"
                    self._log.append(f"[MessageBus] Handler hatası: {e}")

        return message.id

    def broadcast(self, sender: str, msg_type: str, content: str, exclude: list = None):
        """Tüm ajanlara mesaj gönderir."""
        exclude = exclude or []
        for agent_name in self._queues:
            if agent_name != sender and agent_name not in exclude:
                msg = Message(sender, agent_name, msg_type, content)
                self.send(msg)

    def get_messages(
        self,
        agent_name: str,
        msg_type: str = None,
        unread_only: bool = True
    ) -> list[Message]:
        """Ajanın mesaj kuyruğundan mesajları çeker."""
        if agent_name not in self._queues:
            return []

        messages = self._queues[agent_name]

        if msg_type:
            messages = [m for m in messages if m.msg_type == msg_type]

        if unread_only:
            messages = [m for m in messages if m.status == "pending"]

        # Okundu olarak işaretle
        for m in messages:
            if m.status == "pending":
                m.status = "delivered"

        return sorted(messages, key=lambda m: m.priority)

    def get_history(self, limit: int = 50) -> list[Message]:
        """Mesaj geçmişini döndürür."""
        return self._history[-limit:]

    def get_log(self) -> list[str]:
        """Mesaj loglarını döndürür."""
        return self._log

    def clear_queue(self, agent_name: str):
        """Ajanın mesaj kuyruğunu temizler."""
        if agent_name in self._queues:
            self._queues[agent_name] = []

    def get_stats(self) -> dict:
        """Mesajlaşma istatistikleri."""
        return {
            "registered_agents": list(self._queues.keys()),
            "total_messages": len(self._history),
            "queue_sizes": {name: len(q) for name, q in self._queues.items()},
            "log_entries": len(self._log),
        }

    def print_status(self):
        """Mesajlaşma durumunu yazdırır."""
        stats = self.get_stats()
        print("\n╔══════════════════════════════════════════════╗")
        print("║     📨 MESSAGE BUS — Durum                    ║")
        print("╠══════════════════════════════════════════════╣")
        print(f"║  Kayıtlı Ajanlar: {', '.join(stats['registered_agents']):<25} ║")
        print(f"║  Toplam Mesaj:    {stats['total_messages']:<25} ║")
        for name, size in stats["queue_sizes"].items():
            print(f"║    {name:<16} {size:>3} bekleyen mesaj        ║")
        print("╚══════════════════════════════════════════════╝\n")
