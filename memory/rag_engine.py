"""
Agency OS V3.0 — RAG (Retrieval-Augmented Generation) Motoru
==============================================================
Vektör hafızadan bağlam çekerek LLM'lere zenginleştirilmiş prompt sunar.
CEO ve Sales ajanları bu motoru kullanarak:
  - Müşteriye özel satış metinleri hazırlar
  - Geçmiş projelerden ders çıkarır
  - Sektörel best-practice bilgilerine erişir

Bu modül, NotebookLM'nin programatik karşılığıdır.
"""

from memory.vector_store import VectorStore


class RAGEngine:
    """
    Retrieval-Augmented Generation motoru.
    
    Kullanım:
        rag = RAGEngine()
        context = rag.get_context("veteriner kliniği için satış metni", top_k=3)
        # context string'ini LLM prompt'una ekle
        
        rag.add_knowledge("Veteriner klinikleri için en iyi yaklaşım...")
        rag.add_playbook("satis_senaryosu_1", "Merhaba, size özel...")
    """

    SIMILARITY_THRESHOLD = 0.7  # %70 ve üzeri benzerlik zorunlu

    def __init__(self):
        self.store = VectorStore()

    # ═══════════════════════════════════════════════
    #   BAĞLAM ÇEKME (RETRIEVAL)
    # ═══════════════════════════════════════════════

    def get_context(
        self,
        query: str,
        collection: str = "knowledge_base",
        top_k: int = 5,
        metadata_filter: dict = None
    ) -> str:
        """
        Sorguya en yakın belgeleri çeker ve %70 eşik değerine göre filtreler.
        
        Args:
            query: Arama sorgusu
            collection: Hangi koleksiyonda aranacak
            top_k: Kaç sonuç döndürülecek
            metadata_filter: Opsiyonel filtre
            
        Returns:
            str: Filtrelenmiş bağlam metni veya boş (halüsinasyon önleme)
        """
        results = self.store.search(
            query=query,
            collection=collection,
            n_results=top_k,
            where=metadata_filter
        )

        if not results:
            return ""

        # %70 Eşik Değer (Threshold) Filtreleme
        # ChromaDB 'distance' döndürür. Benzerlik = 1 - distance
        filtered_results = [
            r for r in results 
            if (1 - r.get("distance", 1.0)) >= self.SIMILARITY_THRESHOLD
        ]

        if not filtered_results:
            print(f"⚠️ [RAG] Eşik değer (%70) altında sonuçlar elendi. (Sorgu: {query[:30]}...)")
            return ""

        context_parts = []
        for i, r in enumerate(filtered_results, 1):
            meta_str = ""
            if r["metadata"]:
                tags = r["metadata"].get("tags", "")
                source = r["metadata"].get("source", "")
                if tags:
                    meta_str += f" [Etiket: {tags}]"
                if source:
                    meta_str += f" [Kaynak: {source}]"

            context_parts.append(
                f"--- Bağlam {i}/{len(filtered_results)}{meta_str} ---\n"
                f"{r['text']}\n"
            )

        return "\n".join(context_parts)

    def get_session_context(self, query: str, top_k: int = 3) -> str:
        """Geçmiş oturum hafızasından bağlam çeker."""
        return self.get_context(query, collection="session_memory", top_k=top_k)

    def get_strategy_context(self, query: str, top_k: int = 3) -> str:
        """Strateji loglarından bağlam çeker."""
        return self.get_context(query, collection="strategy_log", top_k=top_k)

    # ═══════════════════════════════════════════════
    #   BİLGİ EKLEME
    # ═══════════════════════════════════════════════

    def add_knowledge(
        self,
        text: str,
        sector: str = None,
        tags: str = None,
        source: str = "manual",
        doc_id: str = None
    ) -> str:
        """
        Bilgi bankasına yeni bilgi ekler.
        
        Args:
            text: Bilgi metni
            sector: İlgili sektör (örn: "veteriner")
            tags: Etiketler (virgülle ayrılmış)
            source: Kaynak (manual, playbook, web, past_project)
            
        Returns:
            str: Belge ID'si
        """
        metadata = {"source": source}
        if sector:
            metadata["sector"] = sector
        if tags:
            metadata["tags"] = tags

        return self.store.add_memory("knowledge_base", text, metadata, doc_id)

    def add_playbook(self, name: str, content: str, sector: str = None) -> str:
        """
        Satış playbook'u ekler.
        
        Args:
            name: Playbook adı (örn: "veteriner_ilk_temas")
            content: Playbook içeriği
            sector: İlgili sektör
        """
        return self.add_knowledge(
            text=content,
            sector=sector,
            tags="playbook",
            source="playbook",
            doc_id=f"playbook_{name}"
        )

    def add_email_template(self, name: str, content: str, category: str = "outreach") -> str:
        """E-posta şablonu ekler."""
        return self.add_knowledge(
            text=content,
            tags=f"email_template,{category}",
            source="template",
            doc_id=f"template_{name}"
        )

    # ═══════════════════════════════════════════════
    #   AUGMENTED PROMPT OLUŞTURMA
    # ═══════════════════════════════════════════════

    def build_augmented_prompt(
        self,
        user_query: str,
        system_instruction: str = "",
        include_sessions: bool = True,
        include_knowledge: bool = True,
        include_strategy: bool = False,
        top_k: int = 3
    ) -> str:
        """
        RAG destekli zenginleştirilmiş prompt oluşturur.
        
        Bu prompt doğrudan LLM'e gönderilebilir. Token limitlerine takılmadan
        geçmiş bilgiyi bağlam olarak sunar (NotebookLM etkisi).
        
        Args:
            user_query: Kullanıcının sorusu veya talimatı
            system_instruction: Sistem talimatı (opsiyonel)
            include_sessions: Geçmiş oturumları dahil et
            include_knowledge: Bilgi bankasını dahil et
            include_strategy: Strateji loglarını dahil et
            top_k: Her kaynaktan kaç sonuç çekilecek
        """
        sections = []

        if system_instruction:
            sections.append(f"## Sistem Talimatı\n{system_instruction}\n")

        if include_knowledge:
            kb_context = self.get_context(user_query, "knowledge_base", top_k)
            if kb_context:
                sections.append(f"## 📚 Bilgi Bankası (İlgili Bilgiler)\n{kb_context}")

        if include_sessions:
            session_context = self.get_session_context(user_query, top_k)
            if session_context:
                sections.append(f"## 💾 Geçmiş Oturumlar\n{session_context}")

        if include_strategy:
            strategy_context = self.get_strategy_context(user_query, top_k)
            if strategy_context:
                sections.append(f"## 🎯 Strateji Logları\n{strategy_context}")

        sections.append(f"## 🎤 Kullanıcı Talebi\n{user_query}")

        return "\n\n".join(sections)

    # ═══════════════════════════════════════════════
    #   BAŞLANGIÇ VERİLERİ YÜKLEME
    # ═══════════════════════════════════════════════

    def load_initial_playbooks(self):
        """Başlangıç playbook'larını ve şablonlarını yükler."""
        loaded = 0

        # Veteriner sektörü playbook'u
        self.add_playbook("veteriner_satis", """
## 🐾 Veteriner Kliniği — Satış Playbook'u

### Hedef Müşteri Profili
- Bandırma ve çevre ilçelerdeki veteriner klinikleri
- Google'da 4+ puan, 20+ yorum alan aktif klinikler
- Web sitesi olan ama mobil uygulaması olmayan klinikler

### Değer Önerisi (Value Proposition)
"Hayvanseverler klinik aradığında ilk sizi bulsun. Randevu, aşı takvimi ve 
pet sağlık kaydı — hepsi tek uygulamada."

### ROI Hesaplaması
- Aylık ortalama yeni müşteri kazanımı: +15-20 hasta sahipliği
- Randevu no-show oranında düşüş: %35 → %10
- Müşteri sadakat artışı: Uygulama kullanıcıları %60 daha sadık

### İtiraz Yönetimi
1. "Çok pahalı" → "Aylık 2-3 yeni müşteri kazanırsanız yatırım 3 ayda geri döner."
2. "Web sitemiz var zaten" → "Web sitesi masaüstü için. Müşterilerinizin %85'i telefondan arıyor."
3. "Zamanım yok" → "Biz her şeyi yapıyoruz. Siz sadece onaylayın."
        """.strip(), sector="veteriner")
        loaded += 1

        # Genel satış playbook'u
        self.add_playbook("genel_satis", """
## 📞 Genel Satış Playbook'u — Soğuk Erişim

### İlk Temas Kuralları
1. E-posta konusu kısa ve merak uyandırıcı olmalı (max 7 kelime)
2. İlk cümle kişiselleştirilmeli (işletme adı + lokasyon)
3. Değer önerisi 2 cümlede net ifade edilmeli
4. CTA (Call to Action) tek ve net olmalı: "15 dakikalık demo görelim mi?"

### 3-7 Takip Kuralı
- Gün 1: İlk temas (merak uyandırma)
- Gün 3: Takip 1 (değer hatırlatma)
- Gün 5: Takip 2 (sosyal kanıt / referans)
- Gün 7: Son şans (kıtlık prensibi)

### E-posta İpuçları
- Gönderim saati: 09:00-11:00 arası (iş saatleri başlangıcı)
- Konu satırında emoji kullanma (spam filtresi tetikler)
- HTML formatı yerine düz metin tercih et (daha samimi)
- Günlük max 30-50 mail (inbox warming)
        """.strip())
        loaded += 1

        # İlk temas e-posta şablonu
        self.add_email_template("ilk_temas", """
Konu: {business_name} için özel bir fikrimiz var

Merhaba {contact_name},

{location} bölgesindeki {business_name} klinik/işletmenizi inceledim — 
{google_rating} puanla {google_reviews} değerlendirme almışsınız, bu gerçekten 
etkileyici bir başarı!

Size bir teklifim var: İşletmenize özel bir mobil uygulama demosu hazırladık. 
Müşterileriniz telefonlarından kolayca randevu alabilecek, bildirimlerle 
hatırlatma yapabilecek.

15 dakikanızı ayırıp demoyu birlikte görmek ister misiniz?

Saygılarımla,
Agency OS Ekibi
        """.strip(), category="outreach")
        loaded += 1

        # Takip e-posta şablonu
        self.add_email_template("takip_1", """
Konu: Geçen hafta gönderdiğim demo hakkında

Merhaba {contact_name},

Geçen hafta {business_name} için hazırladığımız mobil uygulama demosundan 
bahsetmiştim. Belki yoğun bir dönemdeydiniz.

Sadece hatırlatmak istedim — demoyu 5 dakikada gösterebilirim. 
Beğenmezseniz hiçbir yükümlülük yok.

Bu hafta 15 dakikanız müsait mi?

İyi çalışmalar,
Agency OS Ekibi
        """.strip(), category="follow_up")
        loaded += 1

        # Karpathy kuralları
        self.add_knowledge("""
## 🧠 Karpathy Kuralları — Ajan Davranış Rehberi

### Kural 1: Think Before Coding
Herhangi bir aksiyon almadan önce:
- Varsayımları listele ve doğrula
- Planı bir cümleyle özetle
- "Bu en basit çözüm mü?" diye sor

### Kural 2: Simplicity First
- Her zaman en az maliyetli ve en basit yolu seç
- Karmaşık bir çözüm yerine basit ama çalışan çözümü tercih et
- "Bunu daha basit yapabilir miyim?" sorusunu sor

### Kural 3: Surgical Change
- Tüm sistemi baştan yazma, sadece sorunlu yeri değiştir
- Değişiklik kapsamını minimize et
- Her değişikliğin etkisini değerlendir

### Kural 4: Goal Driven
- Her aksiyonun nihai hedefe katkısını sorgula
- "Bu beni hedefe yaklaştırıyor mu?" sorusunu sor
- Hedefe katkısı olmayan işleri atla
        """.strip(), tags="karpathy,rules,system", source="system")
        loaded += 1

        print(f"✅ [RAG] {loaded} başlangıç belgesi yüklendi.")
        return loaded
