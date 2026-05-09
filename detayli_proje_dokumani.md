# 🇹🇷 Otonom Türkçe NLP Çok-Ajanlı (Multi-Agent) Sistemi: Kapsamlı Proje ve Mimari Raporu

## 1. Projenin Temel Amacı ve Genel Çerçevesi

Bu proje; Türkçe dilinin matematiksel, morfolojik ve sondan eklemeli (agglutinative) yapısını modern yapay zeka teknolojileriyle harmanlayan, tam otonom bir **Multi-Agent (Çoklu Ajan) Boru Hattıdır**. Geleneksel yapay zeka modelleri genellikle sadece İngilizce üzerine kurgulanmışken, bu projenin temel hedefi Büyük Dil Modellerinin (LLM) Türkçenin derinliklerine inerek kelime köklerini, çekim/yapım eklerini, ünlü uyumu gibi dilbilgisi kurallarını kavramasını sağlamaktır.

Sistem, internetin en büyük bilgi havuzlarından biri olan Wikipedia'dan anlık ve gerçek veriler çekerek bu verileri analiz eder. En önemlisi; anlamsız, rastgele harf yığınlarından oluşan **uydurma kelimeler üretmeyi kesinlikle reddeder**. Bunun yerine TDK (Türk Dil Kurumu) kurallarına ve Türkçenin ses/şekil bilgisi yasalarına %100 sadık kalarak, daha önce hiç kullanılmamış ancak teorik olarak dilde var olabilecek, mantıklı, dil kurallarına uyan ve anlam ifade eden yepyeni kelimeler türetir. Üretilen bu kelimelerin anlamlarının sadece kelime düzeyinde kalmaması için de bu kelimeleri içinde barındıran tamamen yeni cümleler ve paragraflar oluşturur.

---

## 2. Sistem Mimarisi ve İşleyiş Haritası

Projemizi klasik bir yazılım projesinden ayıran en büyük etken, bünyesinde modüler olarak çalışan, birbirini denetleyen ve birbirine veri aktaran 9 farklı mikro yapay zeka ajanının (Agent) bulunmasıdır. Adeta sanal bir "Dilbilim Laboratuvarı" gibi çalışan bu sistemin mimarisi aşağıda görselleştirilmiştir:

```mermaid
graph TD
    subgraph Dış Kaynaklar
        W[Wikipedia Türkiye]
        G[Groq API / Llama-3 70B]
    end

    subgraph Otonom Ajanlar (Agents)
        A1[1. Navigation Agent<br>Yonlendirme ve İndirme]
        A2[2. Extraction Agent<br>Filtreleme ve Kelime Seçimi]
        A3[3. Morphology Agent<br>Kök-Ek Ayrıştırma]
        A4[4. Quality Control Agent<br>TDK Kuralları ve Düzeltme]
        A5[5. Pattern Learning Agent<br>Matematiksel Ek Formülleri]
        A6[6. Word Generation Agent<br>Yeni Türkçe Kelime Sentezi]
        A7[7. Scoring & Validation<br>Kalite Filtresi ve Puanlama]
        A8[8. Sentence Gen. Agent<br>Bağlamsal Metin / Kompozisyon]
        A9[9. Storage Agent<br>Kalıcı Hafıza Kaydı]
    end

    W -->|Ham HTML ve Metin| A1
    A1 -->|Arındırılmış Metin| A2
    A2 -->|Saf Türkçe Kelimeler| A3
    A3 <-->|LLM Analizi| G
    A3 -->|Kök ve Ek Haritası| A4
    A4 <-->|Doğrulama ve Hata Onarımı| G
    A4 -->|Onaylanmış Analizler| A5
    A5 <-->|Soyut Kural Çıkarımı| G
    A5 -->|Morfolojik Kalıplar| A6
    A6 <-->|Türetilmiş Yeni Kelimeler| G
    A6 -->|Yeni Kelimeler Havuzu| A7
    A7 <-->|Doğruluk Skoru Testleri| G
    A7 -->|Barajı Geçen Kelimeler| A8
    A7 -->|Kayıt İşlemi| A9
    A8 <-->|Kompozisyon Sentezi| G
    A8 -->|Oluşturulan Paragraf| A9
    A9 -->|Veritabanına Yazma| Data[(Data Klasörü<br>.txt Logları)]
```

Her ajan, görevi bittiğinde elde ettiği rafine veriyi bir sonraki ajana devrederek işlem zincirini (pipeline) devam ettirir. Bu hiyerarşik akış, hatayı en aza indirgeyip verimi maksimize etmeyi hedefler.

---

## 3. Ajanların (Agent) Mimarideki Detaylı Görevleri ve Algoritmik Sorumlulukları

Projedeki 9 ajanın her biri kendine ait bir betik (script) içerisinde çalışır ve kendi özgelleştirilmiş istem (prompt) algoritmalarına sahiptir.

### 3.1. Navigation Agent (Yönlendirme Ajanı)
Sistemin kapısıdır. Bot olduğu anlaşıldığında Wikipedia sunucularının engellemesini (HTTP 403 Forbidden Error) aşabilmek adına gelişmiş "User-Agent" rotasyon mekanizmalarına sahiptir. Görevi; belirlenen veya rastgele seçilen konularda (Biyoloji, Tarih, Felsefe vb.) tr.wikipedia.org üzerinden araştırma yapmak, konuyla eşleşen makaleyi bulup HTML etiketlerinden arındırarak salt metin haline getirmektir.

### 3.2. Extraction Agent (Çıkarma ve Filtreleme Ajanı)
İndirilen devasa makale metinlerini inceleyen temizlik robotudur. Sadece Türkçe karakterlerden oluşan gerçek ifadeleri filtrelemek için **Regex (Düzenli İfadeler)** kullanır. Rakamlar, "ve", "ile" gibi bağlaçlar, yabancı dildeki isimler ve teknik terimleri eleyerek; analiz edilmeye en müsait, kök ve eklerine ayrılabilecek yüksek kaliteli Türkçe kelimeleri seçer.

### 3.3. Morphology Agent (Morfoloji ve Yapı Ajanı)
En ağır analitik yükü üstlenen kısımdır. Saf kelime listesini Groq API aracılığıyla Llama 3 modeline gönderir. Modelin Türkçe "Sondan Eklemeli" mantığını anlamasını sağlayacak özel prompt mühendisliği stratejileriyle, her kelimeyi şu özelliklerine göre ayrıştırır:
* **Kök:** Kelimenin özü (Örn: Göz).
* **Ekler:** Yapım ve Çekim ekleri sırasına göre (Örn: -lük, -çü).
* **Köken:** Sözcüğün Türkçe olup olmadığı veya Arapça/Farsça geçmişi araştırması.

### 3.4. Quality Control Agent (Kalite Kontrol Ajanı)
Sistemin "Dil Bilgisi Öğretmeni"dir. Önceki adımda yapılmış olabilecek hataları bulmakla ve **otomatik onarmakla** sorumludur. Örneğin; LLM yanlışlıkla bir fiil köküne isimden isim yapım eki getirmişse, ünlü uyumu bozulmuşsa (Büyük ve Küçük Ünlü Uyumu kuralı) ya da Türkçe fonetiğine ters bir durum vizyona girmişse bunu anında tespit eder ve doğrusu ile değiştirir. Bu ajan, ürettiğimiz verinin %100 temiz olmasını sağlar.

### 3.5. Pattern Learning Agent (Kalıp Öğrenme Ajanı)
Temizlenen ve onaylanan kelime matrislerindeki "Mantıksal İlişkileri" keşfeder. Örneğin, "Gözlük" ve "Buzluk" kelimelerini görünce şu kuralı matematiksel olarak çıkartır: `İsim Kökü + lUk -> Eşya bildiren yeni isim`. Sistem bu şekilde kural ezberlemek yerine, "makine öğrenmesine" yaraşır biçimde kural oluşturmayı bizzat kendisi tecrübe eder.

### 3.6. Word Generation Agent (Kelime Üretim Ajanı)
Önceki aşamada elde edilen "Kalıpları" alır, halihazırda var olan Türkçe kök havuzuna uyarlar ve **Yepyeni kelimeler** üretir.
* *Örnek İşleyiş:* Sistem "Evren" ismine "sel" ekini uygun görerek "Evrensel" yapmış mantığını öğrenip, sistemin aklına gelen başka bir kelime kökü ile TDK kurallarına ve anlamsal boşluğa uygun yeni türevler ("Örn: Bilişimci, Algısal" gibi gerçek dünyada var olan ancak sistemin o an ilk defa keşfettiği/ürettiği mantıklı yapılarda kelimeler) yaratır. Saçmalama (Hallucination) engelleme filtrelerine sahiptir.

### 3.7. Scoring & Validation Agent (Doğruluk Skoru ve Kalite Kontrol Ajanı)
Word Generation Agent tarafından üretilen kelimelerin kalite güvencesini (QA) sağlayan güvenlik duvarıdır. Her yeni kelimeyi 3 ana kritere göre 0-100 arasında puanlar:
* **Fonetik Skoru:** Ünlü ve ünsüz harf uyumları.
* **Morfoloji Skoru:** Kök ve ekin doğru birleşimi.
* **Anlam Skoru:** Kelimenin mantıklı ve Türkçenin doğasına uygun olup olmaması.
Eğer kelime belirlenen barajın (Örn: %80) altında bir başarı gösterirse "Reddedildi" olarak işaretlenir ve otonom olarak çöpe atılır. Yalnızca barajı geçen yüksek kaliteli kelimeler kaydedilmek üzere bir sonraki aşamaya iletilir.

### 3.8. Sentence Generation Agent (Cümle Sentezleme Ajanı)
Sistem sadece kelime türetmekle yetinmez, kelimeyi gerçek anlamıyla kullanabildiğini de kantılar. Ürettiği yeni kelimeleri alarak, başlangıçta Wikipedia'dan indirilen konuya uygun bir bağlam içerisinde paragraflar yazar. Doğal dil kompozisyon yeteneği ile bu üretilen yeni metin tam bir "Türkçe Yazar" edası taşır.

### 3.9. Storage Agent (Depolama Ajanı)
Sistemin kalıcı hafızasıdır. Üretilen tüm veriler RAM'de uçucu olarak tutulduğu için bu Agent devreye girip her şeyi diske (`data/` klasörüne) UTF-8 formatında muntazam bir şekilde kaydeder. Kelimeleri kaydederken başarım (*skor*) yüzdelerini de tabloya işler. Dosyalara yazdırma işlemini "Append (Sonuna Ekleme)" metoduyla yaptığı için sistem kapatılıp bir ay sonra açılsa dahi eski öğrenimler ile yeni öğrenimler üst üste binerek devasa ve kalıcı bir sentetik dil veritabanı inşa edilir.

---

## 4. Kullanılan Teknolojiler

* **Diller ve Ortam:** Tamamen `Python (3.8+)` ile inşa edilip nesne yönelimli programlama (OOP) esaslarına sadık kalınmıştır.
* **LLM Sağlayıcı:** `Groq API`. (Sistemimiz gecikmeyi en aza indiren en hızlı In-Memory LLM Inference Engine olan Groq altyapısını; özellikle Meta'nın Llama 3 70B gibi son teknoloji açık kaynaklı devasa modellerini kullanır).
* **Web Scraping:** `BeautifulSoup4` ve `Requests` kütüphaneleri ile Wikipedia belleklerinde gezinilir.
* **Terminal Arayüzü:** Uygulama saf siyah/beyaz konsol çıktıları vermek yerine `Rich` kütüphanesi entegrasyonu ile rengarenk, durum çubukları ve paneller içeren, izlemesi zevkli bir monitöring deneyimi sunar.

---

## 5. Karşılaşılan Zorluklar (Troubleshooting) ve Geliştirilen Çözümler

Böylesine komplike bir yapay zeka entegrasyonu yapılırken birçok problem aşılmıştır:

1. **Wikipedia Engelleri:** `User-Agent` eksiklikleri nedeniyle sitenin HTTP 403 ile botumuzu atması, Headers yönetimi ve delay (gecikmeli bekleme) ile çözülmüştür.
2. **JSON "Parse" Hatası (LLM Halüsinasyonu):** LLM'ler her ne kadar katı formatta (JSON listesi) cevap üretmesi emredilse de, bazen yanıtların başına "*İşte sisteminiz için ayırdığım kelimeler:*" gibi sohbet metinleri ekleyebiliyorlar. Sisteme entegre ettiğimiz sağlam **Regex Ayıklayıcılar (`\{.*\}`)** ile JSON formatı dışındaki tüm gürültüler temizlenmekte, Agent veri kaybı yaşamadan hatayı kendi kendine telafi etmektedir.
3. **Karakter Seti Bozulması:** İşletim sistemlerinde (özellikle Windows terminalinde) Türkçe "ş, ç, ğ, ı" gibi pürüzlerin yaşanmaması adına, projenin I/O (Girdi/Çıktı) okuma-yazma akışlarının tümü `encoding="utf-8"` ile garanti altına alınmış ve karakter kaybı 0'a indirilmiştir.

---

## 6. Proje Çıktıları

Projenin başarıya ulaşmasının kanıtı `data/` klasörü içerisinde bırakılan 3 stratejik dosyada yatar:

1. **`kelimeler.txt`**: Sistemin insan üretimi wikipedia'dan kazıdığı, morfolojisine ayırdığı orijinal metin hazinesi.
2. **`yenikelimeler.txt`**: Matematiksel kuralları öğrenmiş robotik sistemin tamamen "0"dan tasarladığı, gerçek dünyada karşılık bulabilecek yepyeni kelimeler ve TDK stili sözlük açıklamaları.
3. **`cumleler.txt`**: Sistemin "Ben bu kelimeyi tesadüfen üretmedim, anlamını da gayet iyi biliyorum" dediğinin kanıtı olan deneme ve akademik yazılar koleksiyonu.

---

## 7. Genel Değerlendirme ve Vizyon

Bu mimari tasarım; makineye kelime ezberletmek yerine, "kelimenin nasıl yapıldığını" öğretir. Sistemin otonomitesi (başlatıldıktan sonra insan eline ihtiyaç duymadan, sıfırdan son paragrafa kadar kendi kendine veri aktararak, hata düzeltip doğrulayarak öğrenmesi), modern yazılım mühendisliği için "Multi-Agent" kavramının en ideal kullanım durumarından birisidir. Gelecekte modül eklemeleriyle birlikte yeni dillere hızla uyarlanabilir, genişletilebilir ve çok daha katmanlı bir Doğal Dil İşleme (NLP) altyapısına dönüştürülebilir.

