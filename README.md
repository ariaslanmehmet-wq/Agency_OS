# 🚀 Agency OS — Ultimate V3.0

**Yapay Zeka Ajansı İşletim Sistemi**

> Müşteri bulma, strateji geliştirme, satış, teknik kurulum ve sonsuz hafıza yönetimini tek bir otonom yapıda birleştiren "Super-Agent" mimarisi.

---

## 🏗️ Mimari

```
┌─────────────────────────────────────────────────┐
│                 🎩 CEO Ajan (Jarvis)             │
│              Orkestratör / Karar Verici          │
├────────────┬──────────────┬─────────────────────┤
│ 🔍 Scout   │  📞 Sales    │  ⚙️ Engineer         │
│ Veri Keşfi │  İletişim    │  Kod & Kurulum       │
├────────────┴──────────────┴─────────────────────┤
│  🧬 ChromaDB  │  📚 RAG  │  💾 Session Memory   │
├────────────────┴──────────┴─────────────────────┤
│  📋 CRM (SQLite)  │  🌐 Scraper (BS4)          │
│  📧 SMTP  │  💳 Stripe  │  🐙 GitHub             │
└─────────────────────────────────────────────────┘
```

## ⚡ Hızlı Başlangıç

```bash
# 1. Sanal ortam oluştur
python3 -m venv venv
source venv/bin/activate

# 2. Bağımlılıkları kur
pip install -r requirements.txt

# 3. Çevre değişkenlerini ayarla
cp .env.example .env
# .env dosyasını düzenleyip API anahtarlarını girin

# 4. Sistemi başlat
python main.py
```

## 📁 Proje Yapısı

| Dizin | Açıklama |
|-------|----------|
| `config/` | Merkezi ayarlar ve LLM Router |
| `core/` | Orkestratör ve mesajlaşma |
| `agents/` | CEO, Scout, Sales, Engineer ajanları |
| `skills/` | Ajan yetenekleri (arama, scraping, e-posta...) |
| `memory/` | ChromaDB vektör hafıza ve RAG |
| `crm/` | SQLite CRM veritabanı |
| `dashboard/` | FastAPI web paneli |
| `workflows/` | Otonom iş akışları |
| `guardrails/` | Güvenlik ve Karpathy kuralları |
| `learning/` | Otonom öğrenme motoru |

## 🔧 Teknolojiler

- **Python 3.12+** / **CrewAI** / **Gemini 2.5 Pro**
- **ChromaDB** (vektör hafıza) / **SQLite** (CRM)
- **BeautifulSoup4** (web scraping)
- **FastAPI** (dashboard) / **Stripe** (ödeme) / **PyGithub** (teslimat)

## 📝 Lisans

Özel kullanım — Tüm hakları saklıdır.

---

*Agency OS V3.0 — Son Güncelleme: 30 Nisan 2026*
