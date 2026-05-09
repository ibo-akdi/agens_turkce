"""
Morphology Agent — Türkçe Morfolojik Analiz
Groq API kullanarak her kelimenin kök ve ek ayrımını yapar.
"""
import json
import re
from agents.base_agent import BaseAgent
from utils.groq_client import GroqClient


class MorphologyAgent(BaseAgent):
    """Kelimelerin morfolojik analizini yapan agent."""

    def __init__(self):
        super().__init__(
            name="Morphology Agent",
            emoji="[MOR]",
            description="Kelimelerin kök-ek ayrımını Groq API ile yapıyor...",
        )
        self.groq = GroqClient()

    def execute(self, data: dict) -> dict:
        kelimeler = data.get("kelimeler", [])
        if not kelimeler:
            raise ValueError("Analiz edilecek kelime yok!")

        self.log(f"{len(kelimeler)} kelime analiz edilecek...")

        # Groq LLM ile morfolojik analiz
        analiz_sonuclari = self._analyze_morphology(kelimeler)

        self.log_success(f"{len(analiz_sonuclari)} kelime analiz edildi")

        # Sonuçları göster
        for item in analiz_sonuclari:
            kok = item.get("kok", "?")
            ekler = item.get("ekler", "yok")
            yapi = item.get("yapi", "?")
            self.log(f"  [bold]{item['kelime']}[/bold] -> kok: {kok} | ekler: {ekler} | yapi: {yapi}")

        data["morfoloji"] = analiz_sonuclari
        return data

    def _analyze_morphology(self, kelimeler: list) -> list:
        """Groq API ile kelimelerin morfolojik analizini yapar."""
        words_str = ", ".join(kelimeler)

        system_prompt = """Sen bir Türkçe dilbilim (morfoloji) uzmanısın. 
Görevin verilen kelimelerin morfolojik analizini yapmaktır.

Her kelime için şunları belirle:
1. kök: Kelimenin kökü (ek almamış hâli)
2. ekler: Aldığı ekler (virgülle ayrılmış)
3. yapi: "basit", "türemiş" veya "birleşik"
4. koken: "Türkçe", "Arapça", "Farsça", "Fransızca", "İngilizce" vb.

ZORUNLU ÇIKTI FORMATI (JSON dizisi):
[
  {"kelime": "öğretmen", "kok": "öğret", "ekler": "-men", "yapi": "türemiş", "koken": "Türkçe"},
  ...
]

SADECE JSON dizisi döndür, başka hiçbir şey yazma. Açıklama yazma."""

        user_prompt = f"""Aşağıdaki Türkçe kelimelerin morfolojik analizini yap.

Kelimeler: {words_str}

SADECE JSON dizisi olarak yanıt ver."""

        response = self.groq.chat(system_prompt, user_prompt)

        # JSON parse
        try:
            # Markdown kod bloğu varsa temizle
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
            cleaned = re.sub(r'\s*```$', '', cleaned)
            results = json.loads(cleaned)
            if isinstance(results, list):
                return results
        except json.JSONDecodeError:
            self.log_warning("JSON parse hatası, satır bazlı parse deneniyor...")
            return self._fallback_parse(response, kelimeler)

        return []

    def _fallback_parse(self, response: str, kelimeler: list) -> list:
        """JSON parse başarısız olursa yedek parse metodu."""
        results = []
        for kelime in kelimeler:
            results.append({
                "kelime": kelime,
                "kok": kelime,
                "ekler": "belirsiz",
                "yapi": "belirsiz",
                "koken": "belirsiz",
            })
        return results
