# 🇹🇷 Türkçe NLP Çok-Ajanlı Sistem (Multi-Agent System)

Bu proje, Türkçe dil yapısını ayrıştırmak, morfolojik kalıpları öğrenmek ve bu kalıpları kullanarak TDK kurallarına uygun yepyeni ve anlamlı Türkçe kelimeler (ve bunlardan oluşan metinler) üretebilmek için geliştirilmiş **tam otonom yapay zeka (Agent) boru hattıdır (pipeline)**. 

Wikipedia üzerinden gerçek dünyadaki Türkçe verileri toplayarak Groq LLM (Llama 3.3 70B) altyapısında çalışır.

---

## 🛠 Sistem Gereksinimleri

* **İşletim Sistemi:** Windows (Test Edildi), macOS, Linux
* **Python Sürümü:** Python 3.8 veya üzeri
* **Gerekli Paketler:** `groq`, `requests`, `beautifulsoup4`, `rich`
* **API Key:** Geçerli bir Groq API anahtarı.

---

## 🚀 Kurulum Adımları

1. **Gerekli kütüphaneleri yükleyin:**
   Python terminalinizde projenin bulunduğu klasöre (örneğin `Agents`) gidin ve aşağıdaki komutu çalıştırarak gerekli paketleri indirin:
   ```bash
   pip install -r requirements.txt
   ```
   *(Veya alternatif olarak: `pip install groq requests beautifulsoup4 rich`)*

2. **API Anahtarını Hazırlayın:**
   Sistem `config.py` içerisinde tanımlı standart bir test API key'ine sahiptir. Ancak profesyonel kullanımlar için sistem çevre değişkenlerine kendi anahtarınızı eklemeniz önerilir:
   * **Windows İçin:** `set GROQ_API_KEY=sizin_api_anahtariniz` 
   * **Linux/Mac İçin:** `export GROQ_API_KEY=sizin_api_anahtariniz`

---

## ⚙️ Dosya ve Klasör Yapısı

* `main.py`: **Sistemi başlatan ana orkestratör dosyadır.** Tüm agent'ları sırayla çalıştırır.
* `config.py`: Prompt parametreleri, dosya yolları, limitler (en az 10 kelime seçilmesi vb.) gibi genel ayarları barındırır.
* `agents/`: Akıllı robotların (agent) bulunduğu dizindir.
  * `base_agent.py`: Taslak şablon (Süre ölçümü ve konsol çıktılarını düzenler).
  * `navigation_agent.py`: Wikipedia Türkiye sunucularına bağlanır ve rastgele/belirli konularda makale arar.
  * `extraction_agent.py`: Çekilen Wikipedia makalesinden gerçek Türkçe kelimeleri süzer.
  * `morphology_agent.py`: Groq API kullanarak kelimeleri Kök ve Ek olarak ayrıştırır.
  * `quality_agent.py`: Ayrıştırılan kelimelerin TDK'ya uygunluğunu denetler, yanlışları otomatik onarır.
  * `pattern_agent.py`: "Fiilden isim yapımı", "Çekim eki kombinasyonu" gibi mantıksal kalıp formülleri çıkarır.
  * `generation_agent.py`: Bu formülleri kullanarak var olan köklerden uydurma olmayan Türkçe kelimeler türetir.
  * `sentence_agent.py`: Üretilen taze kelimeleri kullanarak 1 kompozisyon (paragraf) ve bağımsız cümleler yazar.
  * `storage_agent.py`: Tüm boru hattındaki verileri diske kaydeder.
* `data/`: AI tarafında oluşturulan tüm kelimelerin ve metinlerin çıktı olarak kaydedildiği sistem klasörüdür.

---

## 🏃‍♂️ Sistemi Çalıştırma

Projeyi başlatmak oldukça basittir. Terminalinizden sadece şu komutu girin:

```bash
python main.py
```

Bu komutu çalıştırdığınız an karşınıza renklendirilmiş bir konsol (terminal) akışı gelecektir. Arkanıza yaslanıp sistemi izleyebilirsiniz. Akış aşamaları:

1. **Wikipedia araması yapılır ve metin indirilir.**
2. **Kelime adayları temizlenip seçilir.**
3. **Kelimeler LLM ile kök ve eklere bölünür.**
4. **Hatalı olan analizler tespit edilip doğrusuyla düzeltilir.**
5. **Ek kalıpları (Örn: `KÖK + sel`) öğrenilir.**
6. **Yeni kelimeler üretilir.**
7. **Bu kelimeler bir denemede ve paragrafta harmanlanır.**

---

## 📂 Çıktılar (Data Klasörü)

Boru hattı işlemlerini bitirdiğinde `Agents/data/` klasörü içerisinde 3 adet metin dosyası oluşturur. Sistem tekrarlayan kelimeleri diske yazmaz, her yeni çalışmada bilgi ağacını korur ve genişletir.

1. **`kelimeler.txt`**: Gerçek dünyadan (Wikipedia) çekilen ve morfolojik yapılarına (`Kök`, `Ekler`, `Yapı`, `Köken`) ayrıştırılmış orijinal kelime matrisi.
2. **`yenikelimeler.txt`**: Yapay zekanın morfolojik kalıpları öğrenerek insan müdahalesi olmadan türettiği, dil kurallarına uyan yepyeni Türkçe kelimeler dizini (Örn: `evrimsel`, `bilişimci` vb.) ve kavramsal anlamları.
3. **`cumleler.txt`**: Yapay zekanın kendi ürettiği bu yepyeni kelimeleri kullanarak yazdığı akıcı cümleler listesi ve anlam bütünlüğüne sahip bir Türkçe paragraf.

---

## 🛠 Sorun Giderme (Troubleshooting)

* **403 Forbidden Hatası**: Wikipedia API, botları engelliyorsa `navigation_agent.py` dosyasındaki `User-Agent` başlıklı alan devreye girecektir. Otomatik koruma kodda bulunmaktadır.
* **LLM JSON Parse Hatası**: Nadiren LLM, doğrudan JSON vermek yerine başına sonuna açıklama ekleyebilir. Uygulamanın Regex önleyicileri mevcuttur, bu tarz "Parse" ikazlarında endişelenmeyin, agent otomatik onarımı yapacaktır.
* **Terminal Karakter Bozulması**: Windows UTF-8 desteği kısıtlıdır. Ekranda tam manasıyla Türkçeyi hatasız okumak için terminal özelliklerinden UTF-8 beta seçeneğini aktif edebilirsiniz. Uygulama, dosyalara (`data/` dizini) her şartta pürüzsüz utf-8 Türkçe kayıt atacaktır.
