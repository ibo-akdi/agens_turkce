"""
Pattern Learning Agent — Ek Kalıplarını Öğrenme
Morfolojik analiz sonuçlarından Türkçe ek kalıplarını çıkarır.
"""
import json
import re
from agents.base_agent import BaseAgent
from utils.groq_client import GroqClient


class PatternLearningAgent(BaseAgent):
    """Ek kalıplarını öğrenen agent."""

    def __init__(self):
        super().__init__(
            name="Pattern Learning Agent",
            emoji="[PAT]",
            description="Ek kalıplarını öğreniyor...",
        )
        self.groq = GroqClient()

    def execute(self, data: dict) -> dict:
        morfoloji = data.get("morfoloji", [])
        if not morfoloji:
            raise ValueError("Kalıp çıkarılacak morfolojik veri yok!")

        self.log(f"{len(morfoloji)} kelimeden ek kalıpları çıkarılıyor...")

        # Groq ile kalıp çıkarma
        patterns = self._extract_patterns(morfoloji)

        self.log_success(f"[bold]{len(patterns)}[/bold] ek kalıbı öğrenildi")

        for p in patterns:
            self.log(f"  [cyan]*[/cyan] {p.get('kalip', '?')} -> {p.get('aciklama', '')}")

        data["ek_kaliplari"] = patterns
        return data

    def _extract_patterns(self, morfoloji: list) -> list:
        """Morfolojik veriden ek kalıplarını çıkarır."""
        morfoloji_str = json.dumps(morfoloji, ensure_ascii=False, indent=2)

        system_prompt = """Sen bir Türkçe morfoloji kalıp uzmanısın.
Görevin, verilen morfolojik analizlerden ek kalıplarını (pattern) çıkarmaktır.

Her kalıp için şunları belirle:
1. kalip: Ek kalıbı formülü (ör: "KÖK + -lık", "KÖK + -cı + -lık")
2. ek_tipi: "isimden isim", "isimden fiil", "fiilden isim", "fiilden fiil", "çekim eki"
3. aciklama: Ekin anlamsal işlevi
4. ornekler: Bu kalıbı kullanan kelimeler listesi

ZORUNLU ÇIKTI FORMATI (JSON dizisi):
[
  {"kalip": "KÖK + -lık/-lik", "ek_tipi": "isimden isim", "aciklama": "yer/araç/durum bildiren", "ornekler": ["kitaplık"]},
  ...
]

SADECE JSON dizisi döndür. En az 8 farklı kalıp çıkar."""

        user_prompt = f"""Aşağıdaki morfolojik analizlerden ek kalıplarını çıkar:

{morfoloji_str}

Her kalıbı formülle belirt. SADECE JSON dizisi döndür."""

        response = self.groq.chat(system_prompt, user_prompt)

        try:
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
            cleaned = re.sub(r'\s*```$', '', cleaned)
            results = json.loads(cleaned)
            if isinstance(results, list):
                return results
        except json.JSONDecodeError:
            self.log_warning("Kalıp yanıtı parse edilemedi")
            return []

        return []
