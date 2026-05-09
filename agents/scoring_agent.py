"""
Scoring Agent — Doğruluk Skoru ve Kalite Filtresi
Word Generation Agent tarafından üretilen yeni kelimeleri değerlendirip
puanlar. Barajın (%80) altındaki kelimeleri eler.
"""
import json
import re
from agents.base_agent import BaseAgent
from utils.groq_client import GroqClient

class ScoringAgent(BaseAgent):
    """Üretilen yeni kelimelerin kalitesini ölçen ve skorlayan agent."""

    def __init__(self, threshold: int = 80):
        super().__init__(
            name="Scoring & Validation Agent",
            emoji="[SCORE]",
            description="Üretilen kelimelerin kalite ve doğruluk skorunu hesaplıyor...",
        )
        self.groq = GroqClient()
        self.threshold = threshold

    def execute(self, data: dict) -> dict:
        yeni_kelimeler = data.get("yeni_kelimeler", [])
        
        if not yeni_kelimeler:
            self.log_warning("Değerlendirilecek kelime yok! (Önceki adımda türetilmemiş)")
            return data

        self.log(f"Toplam {len(yeni_kelimeler)} kelime QA testine tabi tutuluyor (Baraj Skoru: %{self.threshold})...")
        
        # LLM'e yollayıp değerlendirme alma
        degerlendirilenler = self._evaluate_words(yeni_kelimeler)
        
        gecenler = []
        
        # Orijinal matristeki kelimeler ile eşleştir
        for p in degerlendirilenler:
            kelime = p.get("kelime", "?")
            fonetik = p.get("fonetik_skoru", 0)
            morfoloji = p.get("morfoloji_skoru", 0)
            anlam = p.get("anlam_skoru", 0)
            genel_skor = p.get("genel_skor", 0)
            
            if not genel_skor:
                genel_skor = (fonetik + morfoloji + anlam) // 3
            
            if genel_skor >= self.threshold:
                self.log_success(f"[bold green]{kelime}[/bold green] -> Skor: %{genel_skor} (Başarılı) [F:{fonetik}, M:{morfoloji}, A:{anlam}]")
                for orig in yeni_kelimeler:
                    if orig.get("kelime") == kelime:
                        orig["skor"] = genel_skor
                        gecenler.append(orig)
                        break
            else:
                self.log_error(f"[bold red]{kelime}[/bold red] -> Skor: %{genel_skor} (REDDEDİLDİ)")

        self.log(f"Barajı geçen kelime sayısı: {len(gecenler)}", style="bright_blue")
        
        # Veriyi güncelle
        data["yeni_kelimeler"] = gecenler
        return data

    def _evaluate_words(self, yeni_kelimeler: list) -> list:
        # LLM'e orijinal formları göndermek için optimize ediyoruz
        gonderilecek = [{"kelime": k.get("kelime"), "kok": k.get("kok"), "ekler": k.get("ekler")} for k in yeni_kelimeler]
        kelimeler_json = json.dumps(gonderilecek, ensure_ascii=False, indent=2)
        
        system_prompt = """Sen acımasız bir Türkçe denetim uzmanısın.
Görevin, sana verilen türetilmiş kelimeleri 3 kriterde 0-100 arası puanlamaktır.

KRİTERLER:
1. fonetik_skoru: Büyük/küçük ünlü uyumuna, sertleşme/yumuşama kurallarına uyuyor mu? (Örn: 100)
2. morfoloji_skoru: Ek sıralaması (Kök + Yapım Eki vs) doğru mu? (Örn: 90)
3. anlam_skoru: Kelimenin oluşturmak istediği anlam Türkçede mantıklı bir kullanım yaratır mı? Uydurma veya zorlama mı duruyor yoksa gerçekte olabilecek doğal bir form mu? (Örn: 85)

Tüm sonuçları aşağıdaki JSON dizisi formatında ve matematik ortalaması (genel_skor) ile döndür:
[
  {
    "kelime": "bilişimci",
    "fonetik_skoru": 100,
    "morfoloji_skoru": 100,
    "anlam_skoru": 95,
    "genel_skor": 98
  }
]
SADECE JSON dizisi döndür, başka hiçbir karakter veya açıklama üretme."""

        user_prompt = f"Değerlendirilecek Kelimeler:\n{kelimeler_json}\n\nSADECE JSON döndür."

        response = self.groq.chat(system_prompt, user_prompt, temperature=0.1)
        
        try:
            cleaned = response.strip()
            cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
            cleaned = re.sub(r'\s*```$', '', cleaned)
            results = json.loads(cleaned)
            if isinstance(results, list):
                return results
        except json.JSONDecodeError:
            self.log_warning("Skorlama yanıtı parse edilemedi")
            return []
        
        return []
