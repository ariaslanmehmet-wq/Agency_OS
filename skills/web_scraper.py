"""
Agency OS V3.0 — Web Scraper Skill'i
======================================
BeautifulSoup4 ile web sitelerini tarar ve yapılandırılmış veri çıkarır.
Ayrıca Google Maps işletme araması (SerpAPI) desteği içerir.
Scout ajanı tarafından kullanılır.
"""

import os
from crewai.tools import tool
from duckduckgo_search import DDGS


@tool("Search Local Business")
def search_local_business(query: str) -> str:
    """
    Belirli bir sektör ve lokasyondaki işletmeleri aramak için kullanılır.
    Kullanım: query (aranacak işletme türü ve konum, örn: 'Bandırma veteriner')
    Google Maps üzerinden yapılandırılmış işletme verilerini döndürür.
    """
    serpapi_key = os.environ.get("SERPAPI_KEY")

    # Yöntem 1: SerpAPI ile Google Maps araması
    if serpapi_key:
        try:
            from serpapi import GoogleSearch
            params = {
                "engine": "google_maps",
                "q": query,
                "type": "search",
                "api_key": serpapi_key,
                "hl": "tr",
                "num": 10
            }
            search = GoogleSearch(params)
            results = search.get_dict()
            local_results = results.get("local_results", [])

            if not local_results:
                raise Exception("Google Maps'te sonuç bulunamadı, DuckDuckGo'ya geçiliyor.")

            businesses = []
            for biz in local_results[:10]:
                name = biz.get("title", "Bilinmiyor")
                address = biz.get("address", "Adres yok")
                phone = biz.get("phone", "Telefon yok")
                website = biz.get("website", "Website yok")
                rating = biz.get("rating", "Puan yok")
                reviews = biz.get("reviews", 0)
                biz_type = biz.get("type", "")

                entry = (
                    f"🏢 **{name}**\n"
                    f"   📍 Adres: {address}\n"
                    f"   📞 Telefon: {phone}\n"
                    f"   🌐 Website: {website}\n"
                    f"   ⭐ Puan: {rating} ({reviews} değerlendirme)\n"
                    f"   🏷️ Tür: {biz_type}"
                )
                businesses.append(entry)

            header = f"📊 Google Maps'te '{query}' için {len(businesses)} işletme bulundu:\n"
            return header + "\n\n".join(businesses)

        except ImportError:
            print("[Search Local Business] serpapi paketi bulunamadı, DuckDuckGo'ya geçiliyor...")
        except Exception as e:
            print(f"[Search Local Business] SerpAPI hatası: {str(e)[:80]}, DuckDuckGo'ya geçiliyor...")

    # Yöntem 2: DuckDuckGo Fallback
    try:
        search_queries = [
            f"{query} iletişim telefon email",
            f"{query} site:google.com/maps",
        ]

        all_results = []
        for sq in search_queries:
            try:
                results = DDGS().text(sq, max_results=5)
                for r in list(results):
                    title = r.get('title', '')
                    body = r.get('body', '')
                    url = r.get('href', '')
                    all_results.append(f"🏢 **{title}**\n   {body}\n   🌐 URL: {url}")
            except Exception:
                continue

        if all_results:
            unique_results = list(dict.fromkeys(all_results))
            header = f"📊 DuckDuckGo'da '{query}' için {len(unique_results)} sonuç bulundu:\n"
            return header + "\n\n".join(unique_results[:10])
        else:
            return f"Sonuç bulunamadı: '{query}' araması için hiçbir işletme bilgisi bulunamadı."

    except Exception as e:
        return f"Hata: İşletme araması yapılamadı. Detay: {str(e)}"


@tool("Scrape Website")
def scrape_website(url: str) -> str:
    """
    BeautifulSoup4 ile bir web sitesinin içeriğini tarar ve metin olarak döndürür.
    Kullanım: url (taranacak web sitesi adresi)
    SEO analizi, rakip araştırması ve dijital ayak izi inceleme için kullanılır.
    """
    import requests
    from bs4 import BeautifulSoup

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        if not url.startswith("http"):
            url = "https://" + url

        response = requests.get(url, headers=headers, timeout=15, allow_redirects=True)
        if response.status_code != 200:
            return f"Hata: {url} adresine erişilemedi (HTTP {response.status_code})"

        soup = BeautifulSoup(response.text, "html.parser")

        # Gereksiz elementleri kaldır
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()

        # Meta bilgileri çıkar
        title = soup.title.string.strip() if soup.title and soup.title.string else "Başlık yok"
        meta_desc = ""
        meta_tag = soup.find("meta", attrs={"name": "description"})
        if meta_tag:
            meta_desc = meta_tag.get("content", "")

        # Ana metin
        text = soup.get_text(separator="\n", strip=True)
        # Çok uzun metinleri kes
        text = text[:3000]

        result = (
            f"🌐 **{title}**\n"
            f"📝 Meta: {meta_desc[:200]}\n"
            f"📄 İçerik ({len(text)} karakter):\n\n{text}"
        )
        return result

    except Exception as e:
        return f"Hata: Web sitesi taranamadı. Detay: {str(e)}"
