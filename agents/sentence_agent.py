"""
Sentence Generation Agent — Cümle ve Paragraf Üretimi
Üretilen yeni kelimelerle doğal Türkçe cümleler ve paragraf oluşturur.
"""
import json
import re
from agents.base_agent import BaseAgent
from utils.groq_client import GroqClient
import config


class SentenceGenerationAgent(BaseAgent):
    """Üretilen kelimelerle cümle ve paragraf üreten agent."""

    def __init__(self):
        super().__init__(
            name="Sentence Generation Agent",
            emoji="[SEN]",
            description="Üretilen kelimelerle cümle ve paragraf oluşturuyor...",
        )
        self.groq = GroqClient()

    def execute(self, data: dict) -> dict:
        yeni_kelimeler = data.get("yeni_kelimeler", [])
        konu = data.get("konu", "genel")

        if not yeni_kelimeler:
            raise ValueError("Cümle üretimi için kelime yok!")

        kelime_listesi = [item.get("kelime", "") for item in yeni_kelimeler if item.get("kelime")]
        self.log(f"{len(kelime_listesi)} kelime ile cümle üretiliyor...")

        # Groq ile cümle ve paragraf üretimi
        result = self._generate_sentences(kelime_listesi, konu)

        cumleler = result.get("cumleler", [])
        paragraf = result.get("paragraf", "")

        self.log_success(f"[bold]{len(cumleler)}[/bold] cümle üretildi")

        for i, cumle in enumerate(cumleler, 1):
            self.log(f"  [bold]{i}.[/bold] {cumle}")

        if paragraf:
            self.log("")
            self.log("[bold]Paragraf:[/bold]")
            # Paragrafı 80 karakter genişliğinde göster
            words = paragraf.split()
            line = "  "
            for word in words:
                if len(line) + len(word) > 80:
                    self.log(line)
                    line = "  "
                line += word + " "
            if line.strip():
                self.log(line)

        data["cumleler"] = cumleler
        data["paragraf"] = paragraf
        return data

    def _generate_sentences(self, kelimeler: list, konu: str) -> dict:
        """Groq ile cümle ve paragraf üretir."""
        kelime_str = ", ".join(kelimeler)

        system_prompt = f"""Sen bir Türkçe yazardırsen. Görevin, verilen kelimelerle 
doğal, akıcı Türkçe cümleler ve bir paragraf yazmaktır.

KURALLAR:
1. En az {config.MIN_CUMLE_SAYISI} farklı cümle yaz
2. 1 paragraf yaz (en az 4-5 cümleden oluşan)
3. Doğal Türkçe kullan, yapay olmasın
4. Kelime tekrarından kaçın
5. Verilen kelimelerin ÇOĞUNU cümlelerde kullan
6. Cümleler birbirinden bağımsız olabilir ama paragraf tutarlı olmalı
7. Konu: {konu}

ZORUNLU ÇIKTI FORMATI (JSON):
{{
  "cumleler": ["cümle 1", "cümle 2", ...],
  "paragraf": "Paragraf metni..."
}}

SADECE JSON döndür."""

        user_prompt = f"""Şu kelimelerle cümleler ve bir paragraf yaz:

Kelimeler: {kelime_str}

Konu: {konu}

SADECE JSON formatında döndür."""

        response = self.groq.chat(system_prompt, user_prompt, temperature=0.7)

        try:
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
            cleaned = re.sub(r'\s*```$', '', cleaned)
            result = json.loads(cleaned)
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError:
            self.log_warning("Cümle yanıtı parse edilemedi, metin olarak işleniyor...")
            lines = [l.strip() for l in response.strip().split("\n") if l.strip()]
            return {"cumleler": lines[:5], "paragraf": " ".join(lines)}

        return {"cumleler": [], "paragraf": ""}
