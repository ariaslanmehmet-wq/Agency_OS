"""
Agency OS V3.0 — Vektör Hafıza Yöneticisi (ChromaDB)
======================================================
3 koleksiyonlu vektör veritabanı:
  - session_memory: Wrap-up oturum özetleri
  - knowledge_base: Playbook'lar, sektörel bilgiler
  - strategy_log: Strateji kararları ve sonuçları

ChromaDB yerel olarak çalışır, API anahtarı gerektirmez.
"""

import chromadb
from datetime import datetime
from config.settings import Settings


class VectorStore:
    """
    ChromaDB tabanlı vektör hafıza sistemi.
    
    Kullanım:
        store = VectorStore()
        store.add_memory("session_memory", "Bugün 3 lead bulundu...", {"agent": "scout"})
        results = store.search("veteriner kliniği lead", collection="knowledge_base", n=5)
    """

    # Koleksiyon tanımları
    COLLECTIONS = {
        "session_memory": "Wrap-up oturum özetleri ve geçmiş konuşmalar",
        "knowledge_base": "Playbook'lar, sektörel bilgiler ve şablonlar",
        "strategy_log": "Strateji kararları, hipotezler ve sonuçlar",
    }

    def __init__(self):
        Settings.ensure_dirs()
        self._client = chromadb.PersistentClient(
            path=str(Settings.CHROMA_DIR)
        )
        self._collections = {}
        self._init_collections()

    def _init_collections(self):
        """3 koleksiyonu oluşturur veya mevcut olanları yükler."""
        for name, desc in self.COLLECTIONS.items():
            self._collections[name] = self._client.get_or_create_collection(
                name=name,
                metadata={"description": desc}
            )
        print(f"✅ [Memory] ChromaDB başlatıldı — {len(self.COLLECTIONS)} koleksiyon hazır.")

    def get_collection(self, name: str):
        """İsimle koleksiyon döndürür."""
        if name not in self._collections:
            raise ValueError(f"Geçersiz koleksiyon: {name}. Geçerli: {list(self.COLLECTIONS.keys())}")
        return self._collections[name]

    # ═══════════════════════════════════════════════
    #   YAZMA İŞLEMLERİ
    # ═══════════════════════════════════════════════

    def add_memory(
        self,
        collection: str,
        text: str,
        metadata: dict = None,
        doc_id: str = None
    ) -> str:
        """
        Vektör hafızaya metin ekler.
        
        Args:
            collection: Koleksiyon adı (session_memory, knowledge_base, strategy_log)
            text: Saklanacak metin
            metadata: Ek üst veri (agent, timestamp, tags vb.)
            doc_id: Belge kimliği (belirtilmezse otomatik üretilir)
            
        Returns:
            str: Eklenen belge ID'si
        """
        col = self.get_collection(collection)

        if doc_id is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            count = col.count()
            doc_id = f"{collection}_{timestamp}_{count}"

        if metadata is None:
            metadata = {}

        # Zaman damgası ekle
        metadata["created_at"] = datetime.now().isoformat()
        metadata["collection"] = collection

        col.add(
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )

        return doc_id

    def add_batch(
        self,
        collection: str,
        texts: list,
        metadatas: list = None,
        ids: list = None
    ) -> int:
        """
        Toplu belge ekleme.
        
        Args:
            collection: Koleksiyon adı
            texts: Metin listesi
            metadatas: Metadata listesi (opsiyonel)
            ids: ID listesi (opsiyonel, otomatik üretilir)
            
        Returns:
            int: Eklenen belge sayısı
        """
        col = self.get_collection(collection)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_count = col.count()

        if ids is None:
            ids = [f"{collection}_{timestamp}_{base_count + i}" for i in range(len(texts))]

        if metadatas is None:
            metadatas = [{"created_at": datetime.now().isoformat()} for _ in texts]
        else:
            for m in metadatas:
                m["created_at"] = datetime.now().isoformat()

        col.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )

        return len(texts)

    # ═══════════════════════════════════════════════
    #   OKUMA / ARAMA İŞLEMLERİ
    # ═══════════════════════════════════════════════

    def search(
        self,
        query: str,
        collection: str = "knowledge_base",
        n_results: int = 5,
        where: dict = None
    ) -> list:
        """
        Semantik arama yapar.
        
        Args:
            query: Arama sorgusu
            collection: Hangi koleksiyonda aranacak
            n_results: Döndürülecek sonuç sayısı
            where: Metadata filtresi (örn: {"agent": "scout"})
            
        Returns:
            list: [{text, metadata, distance, id}]
        """
        col = self.get_collection(collection)

        if col.count() == 0:
            return []

        kwargs = {
            "query_texts": [query],
            "n_results": min(n_results, col.count()),
        }
        if where:
            kwargs["where"] = where

        results = col.query(**kwargs)

        formatted = []
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                formatted.append({
                    "text": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0,
                    "id": results["ids"][0][i] if results["ids"] else "",
                })

        return formatted

    def get_all(self, collection: str, limit: int = 100) -> list:
        """Koleksiyondaki tüm belgeleri döndürür."""
        col = self.get_collection(collection)

        if col.count() == 0:
            return []

        results = col.get(limit=limit)

        formatted = []
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"]):
                formatted.append({
                    "text": doc,
                    "metadata": results["metadatas"][i] if results["metadatas"] else {},
                    "id": results["ids"][i] if results["ids"] else "",
                })

        return formatted

    def get_by_id(self, collection: str, doc_id: str) -> dict:
        """ID ile belge getirir."""
        col = self.get_collection(collection)
        results = col.get(ids=[doc_id])

        if results and results["documents"]:
            return {
                "text": results["documents"][0],
                "metadata": results["metadatas"][0] if results["metadatas"] else {},
                "id": results["ids"][0],
            }
        return None

    # ═══════════════════════════════════════════════
    #   SİLME İŞLEMLERİ
    # ═══════════════════════════════════════════════

    def delete(self, collection: str, doc_id: str) -> bool:
        """Belge siler."""
        col = self.get_collection(collection)
        try:
            col.delete(ids=[doc_id])
            return True
        except Exception:
            return False

    def clear_collection(self, collection: str) -> int:
        """Koleksiyondaki tüm belgeleri temizler."""
        col = self.get_collection(collection)
        count = col.count()
        if count > 0:
            all_docs = col.get()
            col.delete(ids=all_docs["ids"])
        return count

    # ═══════════════════════════════════════════════
    #   İSTATİSTİK VE DURUM
    # ═══════════════════════════════════════════════

    def get_stats(self) -> dict:
        """Her koleksiyondaki belge sayısını döndürür."""
        stats = {}
        for name in self.COLLECTIONS:
            col = self._collections[name]
            stats[name] = col.count()
        stats["total"] = sum(stats.values())
        return stats

    def print_status(self):
        """Hafıza durumunu terminal'e yazdırır."""
        stats = self.get_stats()
        print("\n╔══════════════════════════════════════════════╗")
        print("║       🧬 AGENCY OS — HAFIZA DURUMU            ║")
        print("╠══════════════════════════════════════════════╣")
        for name, count in stats.items():
            if name == "total":
                continue
            icon = {"session_memory": "💾", "knowledge_base": "📚", "strategy_log": "🎯"}.get(name, "•")
            print(f"║  {icon} {name:<20} {count:>5} belge           ║")
        print(f"║  ──────────────────────────────────────────  ║")
        print(f"║  📊 Toplam:              {stats['total']:>5} belge           ║")
        print(f"║  📁 Dizin: {str(Settings.CHROMA_DIR)[-30:]:<30}     ║")
        print("╚══════════════════════════════════════════════╝\n")
