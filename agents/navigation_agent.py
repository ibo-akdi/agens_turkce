"""
Navigation Agent — Türkçe Wikipedia'da Konu Arama
Wikipedia API kullanarak rastgele veya belirli bir konuda Türkçe makale bulur.
"""
import random
import requests
from agents.base_agent import BaseAgent
import config


# Aranacak varsayılan konular
KONULAR = [
    "Türk edebiyatı",
    "Türk mutfağı",
    "Türkiye coğrafyası",
    "Bilgisayar bilimi",
    "Eğitim",
    "Tarih",
    "Astronomi",
    "Matematik",
    "Fizik",
    "Biyoloji",
    "Spor",
    "Müzik",
    "Mimarlık",
    "Felsefe",
    "Tıp",
]


class NavigationAgent(BaseAgent):
    """Türkçe Wikipedia'dan makale bulan agent."""

    def __init__(self):
        super().__init__(
            name="Navigation Agent",
            emoji="[NAV]",
            description="Türkçe Wikipedia'da konu araması yapıyor...",
        )

    def execute(self, data: dict) -> dict:
        # Rastgele bir konu seç
        konu = random.choice(KONULAR)
        self.log(f"Seçilen konu: [bold yellow]{konu}[/bold yellow]")

        # Wikipedia API ile arama yap
        self.log("Wikipedia API'ye bağlanılıyor...")
        search_results = self._search_wikipedia(konu)

        if not search_results:
            self.log_warning(f"'{konu}' için sonuç bulunamadı, rastgele makale deneniyor...")
            page_data = self._get_random_page()
        else:
            # İlk sonucu al
            page_title = search_results[0]
            self.log(f"Bulunan makale: [bold green]{page_title}[/bold green]")
            page_data = self._get_page_content(page_title)

        if not page_data:
            raise RuntimeError("Wikipedia'dan sayfa içeriği alınamadı!")

        self.log_success(f"Makale başlığı: [bold]{page_data['title']}[/bold]")
        content_preview = page_data["content"][:200].replace("\n", " ")
        self.log(f"İçerik önizleme: {content_preview}...")

        data["konu"] = konu
        data["wiki_title"] = page_data["title"]
        data["wiki_content"] = page_data["content"]
        data["wiki_url"] = page_data.get("url", "")

        return data

    def _search_wikipedia(self, query: str) -> list:
        """Wikipedia'da arama yapar ve sonuç başlıklarını döndürür."""
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": 5,
            "format": "json",
            "utf8": 1,
        }
        headers = {'User-Agent': 'TurkceNLPBot/1.0 (info@example.com)'}
        try:
            resp = requests.get(config.WIKIPEDIA_API_URL, params=params, headers=headers, timeout=15)
            resp.raise_for_status()
            results = resp.json()
            return [item["title"] for item in results.get("query", {}).get("search", [])]
        except Exception as e:
            self.log_warning(f"Arama hatası: {e}")
            return []

    def _get_page_content(self, title: str) -> dict:
        """Belirli bir Wikipedia sayfasının içeriğini alır."""
        params = {
            "action": "query",
            "titles": title,
            "prop": "extracts|info",
            "explaintext": True,
            "exsectionformat": "plain",
            "inprop": "url",
            "format": "json",
            "utf8": 1,
        }
        headers = {'User-Agent': 'TurkceNLPBot/1.0 (info@example.com)'}
        try:
            resp = requests.get(config.WIKIPEDIA_API_URL, params=params, headers=headers, timeout=15)
            resp.raise_for_status()
            pages = resp.json().get("query", {}).get("pages", {})
            for page_id, page in pages.items():
                if page_id == "-1":
                    continue
                return {
                    "title": page.get("title", ""),
                    "content": page.get("extract", ""),
                    "url": page.get("fullurl", ""),
                }
        except Exception as e:
            self.log_warning(f"Sayfa içeriği hatası: {e}")
        return None

    def _get_random_page(self) -> dict:
        """Rastgele bir Türkçe Wikipedia sayfası alır."""
        params = {
            "action": "query",
            "list": "random",
            "rnnamespace": 0,
            "rnlimit": 1,
            "format": "json",
        }
        headers = {'User-Agent': 'TurkceNLPBot/1.0 (info@example.com)'}
        try:
            resp = requests.get(config.WIKIPEDIA_API_URL, params=params, headers=headers, timeout=15)
            resp.raise_for_status()
            random_pages = resp.json().get("query", {}).get("random", [])
            if random_pages:
                return self._get_page_content(random_pages[0]["title"])
        except Exception as e:
            self.log_warning(f"Rastgele sayfa hatası: {e}")
        return None
