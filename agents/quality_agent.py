"""
Quality Control Agent — Morfolojik Analiz Doğrulama
Morphology Agent'ın yaptığı kök-ek ayrımının doğruluğunu kontrol eder.
"""
import json
import re
from agents.base_agent import BaseAgent
from utils.groq_client import GroqClient


class QualityControlAgent(BaseAgent):
    """Morfolojik analiz sonuçlarını doğrulayan agent."""

    def __init__(self):
        super().__init__(
            name="Quality Control Agent",
            emoji="[QC]",
            description="Morfolojik analiz sonuçlarını doğruluyor...",
        )
        self.groq = GroqClient()

    def execute(self, data: dict) -> dict:
        morfoloji = data.get("morfoloji", [])
        if not morfoloji:
            raise ValueError("Kontrol edilecek morfolojik veri yok!")

        self.log(f"{len(morfoloji)} kelime kontrol edilecek...")

        # Groq ile doğrulama
        validated = self._validate_morphology(morfoloji)

        # Doğru ve hatalı olanları ayır
        dogru = [item for item in validated if item.get("dogru", False)]
        hatali = [item for item in validated if not item.get("dogru", False)]

        self.log_success(f"Doğru: [green]{len(dogru)}[/green] | Hatalı: [red]{len(hatali)}[/red]")

        for item in validated:
            status = "[green]OK[/green]" if item.get("dogru") else "[red]XX[/red]"
            kelime = item.get("kelime", "?")
            aciklama = item.get("aciklama", "")
            self.log(f"  {status} [bold]{kelime}[/bold] - {aciklama}")

        # Hatalıları düzelt
        if hatali:
            self.log(f"[yellow]{len(hatali)} hatalı analiz düzeltiliyor...[/yellow]")
            corrected = self._correct_errors(hatali)
            # Düzeltilmiş olanları morfoloji listesinde güncelle
            corrected_map = {item["kelime"]: item for item in corrected}
            for i, item in enumerate(morfoloji):
                if item["kelime"] in corrected_map:
                    morfoloji[i] = corrected_map[item["kelime"]]
                    self.log_success(f"  Düzeltildi: [bold]{item['kelime']}[/bold]")

        data["morfoloji"] = morfoloji
        data["qc_results"] = validated
        return data

    def _validate_morphology(self, morfoloji: list) -> list:
        """Groq ile morfolojik analiz doğrulaması yapar."""
        morfoloji_str = json.dumps(morfoloji, ensure_ascii=False, indent=2)

        system_prompt = """Sen bir Türkçe dilbilim doğrulama uzmanısın. 
Görevin, verilen morfolojik analizlerin doğruluğunu kontrol etmektir.

Her kelime için şunları kontrol et:
1. Kök doğru belirlenmiş mi?
2. Ekler doğru ayrılmış mı?
3. Ek sırası TDK kurallarına uygun mu?
4. Yapı tipi (basit/türemiş/birleşik) doğru mu?

ZORUNLU ÇIKTI FORMATI (JSON dizisi):
[
  {"kelime": "...", "dogru": true, "aciklama": "Kök ve ekler doğru"},
  {"kelime": "...", "dogru": false, "aciklama": "Kök yanlış, doğrusu: ..."}
]

SADECE JSON dizisi döndür."""

        user_prompt = f"""Aşağıdaki morfolojik analizleri kontrol et:

{morfoloji_str}

Her birinin doğru olup olmadığını belirt. SADECE JSON dizisi döndür."""

        response = self.groq.chat(system_prompt, user_prompt)

        try:
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
            cleaned = re.sub(r'\s*```$', '', cleaned)
            results = json.loads(cleaned)
            if isinstance(results, list):
                return results
        except json.JSONDecodeError:
            self.log_warning("Doğrulama yanıtı parse edilemedi, tümü doğru kabul ediliyor")
            return [{"kelime": m["kelime"], "dogru": True, "aciklama": "Parse hatası - varsayılan kabul"} 
                    for m in morfoloji]

        return []

    def _correct_errors(self, hatali: list) -> list:
        """Hatalı analizleri Groq ile düzeltir."""
        kelimeler = [item.get("kelime", "") for item in hatali]
        words_str = ", ".join(kelimeler)

        system_prompt = """Sen bir Türkçe morfoloji uzmanısın. Verilen kelimelerin 
DOĞRU morfolojik analizini yap.

ZORUNLU ÇIKTI FORMATI (JSON dizisi):
[
  {"kelime": "...", "kok": "...", "ekler": "...", "yapi": "...", "koken": "..."}
]

SADECE JSON dizisi döndür."""

        user_prompt = f"""Bu kelimelerin doğru kök-ek analizini yap: {words_str}

SADECE JSON dizisi döndür."""

        response = self.groq.chat(system_prompt, user_prompt)

        try:
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
            cleaned = re.sub(r'\s*```$', '', cleaned)
            results = json.loads(cleaned)
            if isinstance(results, list):
                return results
        except json.JSONDecodeError:
            pass

        return []
