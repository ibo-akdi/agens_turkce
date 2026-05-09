"""
Groq API İstemcisi
Tüm agent'lar bu modül üzerinden Groq LLM'e erişir.
"""
from groq import Groq
import config


class GroqClient:
    """Groq API ile iletişim kuran tekil istemci."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._client = Groq(api_key=config.GROQ_API_KEY)
        return cls._instance

    def chat(self, system_prompt: str, user_prompt: str, temperature: float = None, max_tokens: int = None) -> str:
        """
        Groq API'ye mesaj gönderir ve yanıtı döndürür.

        Args:
            system_prompt: Sistem rolü mesajı
            user_prompt: Kullanıcı mesajı
            temperature: Üretim sıcaklığı (varsayılan: config'den)
            max_tokens: Maksimum token sayısı (varsayılan: config'den)

        Returns:
            LLM yanıt metni
        """
        response = self._client.chat.completions.create(
            model=config.GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature or config.GROQ_TEMPERATURE,
            max_tokens=max_tokens or config.GROQ_MAX_TOKENS,
        )
        return response.choices[0].message.content.strip()
