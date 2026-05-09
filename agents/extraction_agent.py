"""
Extraction Agent — Wikipedia İçeriğinden Türkçe Kelime Çıkarma
Alınan Wikipedia metninden anlamlı Türkçe kelimeleri ayıklar.
"""
import re
from agents.base_agent import BaseAgent
from utils.groq_client import GroqClient
import config


class ExtractionAgent(BaseAgent):
    """Wikipedia metninden Türkçe kelimeleri çıkaran agent."""

    def __init__(self):
        super().__init__(
            name="Extraction Agent",
            emoji="[EXT]",
            description="Wikipedia metninden Türkçe kelimeleri çıkarıyor...",
        )
        self.groq = GroqClient()

    def execute(self, data: dict) -> dict:
        wiki_content = data.get("wiki_content", "")
        wiki_title = data.get("wiki_title", "")

        if not wiki_content:
            raise ValueError("Wikipedia içeriği boş!")

        # Metni kısalt (çok uzun olabilir)
        content_trimmed = wiki_content[:3000]
        self.log(f"İşlenecek metin uzunluğu: {len(content_trimmed)} karakter")

        # ──────────────────────────────────────
        # Adım 1: Basit regex ile kelime adaylarını çıkar
        # ──────────────────────────────────────
        raw_words = self._extract_raw_words(content_trimmed)
        self.log(f"Ham kelime adayı: {len(raw_words)} adet")

        # ──────────────────────────────────────
        # Adım 2: Groq LLM ile anlamlı Türkçe kelimeleri filtrele
        # ──────────────────────────────────────
        self.log("Groq API ile kelime filtreleme başlıyor...")
        filtered_words = self._filter_with_groq(raw_words, wiki_title)

        if len(filtered_words) < config.MIN_KELIME_SAYISI:
            self.log_warning(
                f"Yeterli kelime bulunamadı ({len(filtered_words)}), "
                f"minimum: {config.MIN_KELIME_SAYISI}"
            )
        else:
            self.log_success(f"[bold]{len(filtered_words)}[/bold] Türkçe kelime çıkarıldı")

        for i, word in enumerate(filtered_words, 1):
            self.log(f"  {i:2}. {word}")

        data["kelimeler"] = filtered_words
        return data

    def _extract_raw_words(self, text: str) -> list:
        """Metinden regex ile kelime adaylarını çıkarır."""
        # Türkçe karakterler dahil kelime kalıbı
        words = re.findall(r'\b[a-zA-ZçÇğĞıİöÖşŞüÜâÂîÎûÛ]{3,}\b', text)

        # Küçük harfe çevir, tekrarları kaldır, sırala
        seen = set()
        unique_words = []
        for w in words:
            w_lower = w.lower()
            if w_lower not in seen and len(w_lower) >= 3:
                seen.add(w_lower)
                unique_words.append(w_lower)

        return unique_words[:80]  # İlk 80 aday

    def _filter_with_groq(self, word_candidates: list, topic: str) -> list:
        """Groq LLM kullanarak kelime listesini filtreler."""
        words_str = ", ".join(word_candidates[:60])

        system_prompt = """Sen bir Türkçe dil uzmanısın. Görevin, verilen kelime listesinden 
gerçek, anlamlı, yaygın kullanılan Türkçe kelimeleri seçmektir.

Kurallar:
- Sadece GERÇEK Türkçe kelimeler seç (TDK sözlüğünde bulunan)
- Özel isimler (kişi/yer adları) dahil ETME
- Kısaltmalar dahil ETME
- En az 10, en fazla 20 kelime seç
- Hem basit hem türemiş hem birleşik kelimeler olsun
- Kelimeler morfolojik analiz için uygun olmalı (ek almış kelimeler tercih et)
- Çıktı formatı: Her satırda bir kelime, başka bir şey yazma"""

        user_prompt = f"""Konu: {topic}

Kelime adayları:
{words_str}

Yukarıdaki listeden gerçek, anlamlı Türkçe kelimeleri seç. Her satıra bir kelime yaz, başka hiçbir şey yazma."""

        response = self.groq.chat(system_prompt, user_prompt)

        # Yanıtı parse et
        words = []
        for line in response.strip().split("\n"):
            line = line.strip().strip("-•*").strip()
            # Numaralama varsa kaldır
            line = re.sub(r'^\d+[\.\)]\s*', '', line).strip()
            if line and len(line) >= 3 and line.isalpha():
                words.append(line.lower())

        return words[:20]
