# AI_NOTLARI.md — Yapay Zekâ Kullanım Kaydı (SMDblogs REST API)

Bu dosya, **BPR281 – Python Programlama Final Projesi (SMDblogs Film/Dizi REST API)** kapsamında yapay zekâ asistanıyla yaptığım API tasarımı, veritabanı, doğrulama, test ve dokümantasyon çalışmalarının kaydını içerir. Promptlar sohbet geçmişimden **tam metniyle** alınmıştır.

* **Kullanılan Araç:** Google Antigravity
* **Çalışma Tarzı:** Önce neyin ne olduğunu öğrenip planı oturtma, API ile site ayrımını sorgulama, ardından BPR281 yönergesine uygun temiz bir REST API ve `pytest` test paketi kurma.

---

## 1. API Hakkında Kullanılan Promptlar (Tam Metin)

### Prompt 1 — Veritabanı Şeması ve Temel Yapıyı Öğrenme
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** SQLite şemasını ve veritabanı başlangıç yapısını sadece yazdırmak değil, mantığını da öğrenerek kurmak.
* **Promptun Tam Metni:**
  > faz 1 ri yapalım ama bana öğretmek amacıyla da neyin ne olduğunu açıkla
* **Alınan Yanıtın Özeti:** `schema.sql`, `seed.py`, `requirements.txt` ve `.gitignore` oluşturuldu; `PRIMARY KEY AUTOINCREMENT`, `NOT NULL` kısıtlamaları, parametreli SQL sorguları (`?`) ve veritabanı bağlantısının neden düzgün kapatılması gerektiği açıklandı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Temel SQLite ve şema mantığını oturttuğum için daha sonra `SMDblogAPI` projesindeki `db.py` ve `schema.sql` ayrımını çok rahat kurabildim.

---

### Prompt 2 — Flask Backend ve İlk API Uçları
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Flask üzerinden çalışan ilk REST API uçlarını (`GET /api/icerikler`, `POST /api/icerikler`) ve doğrulama mantığını oluşturmak.
* **Promptun Tam Metni:**
  > faz 2 ile devam edelim
* **Alınan Yanıtın Özeti:** Flask uygulaması kuruldu, `sqlite3.Row` ile JSON dönüşümü sağlandı, `GET /api/icerikler` (`200 OK`) ve `POST /api/icerikler` (`201 Created` / boş başlıkta `400 Bad Request`) uçları yazılıp test edildi.
* **Karar ve Gerekçesi:** **Kabul ettim.** Sonrasında BPR281 projesine geçerken bu temel yapıyı `GET /`, `GET /<id>`, `PUT /<id>` ve `DELETE /<id>` uçlarıyla tam CRUD standardına genişlettim.

---

### Prompt 3 — Site ve API Ayrımı Mimarisini Sorgulama
* **Tarih:** 2026-12-11
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Web arayüzü ile REST API'nin nasıl ayrılması ve API'nin doğrudan nasıl erişilmesi gerektiğini anlamak.
* **Promptun Tam Metni:**
  > apı ile siteyi birbirinden ayrıştırsak  gibi bir mantık düşüyorum siteyle apı haberleşmeli ama apı direk böyle mi erişilmeli
* **Alınan Yanıtın Özeti:** REST API'lerin JSON döndürdüğü için tarayıcı veya istemcilerden doğrudan erişilmesinin normal olduğu; arayüzle API'yi ayırmanın gerçek projelerde çok temiz bir mimari sağladığı açıklandı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Bu konuşma sayesinde web sitesinden tamamen bağımsız, yalnızca JSON döndüren ayrı bir Python REST API (`SMDblogAPI`) kurmanın mantığını netleştirdim.

---

### Prompt 4 — API Doğrulama ve Spam Koruması Düşüncesi
* **Tarih:** 2026-12-16
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** `POST /api/icerikler` ucunun hatalı veya aşırı isteklerden korunması için durum kodları (`400`, `429`) ve veri kontrolü mantığını kurmak.
* **Promptun Tam Metni:**
  > ekleme yerinde spam eklemelerini engellemek için saatte 10 tane ekleme sınırı koyalım bitince ekranda bildirim olarak saatlik sınıra ulaşıldı yazsın
* **Alınan Yanıtın Özeti:** Backend tarafında istek kontrolü yapılarak hatalı isteklerde `400`, sınır aşıldığında `429 Too Many Requests` ve JSON hata mesajı (`{"hata": "..."}`) döndüren mantık uygulandı.
* **Karar ve Gerekçesi:** **Kabul ettim.** Hata yanıtlarının hep JSON formatında ve anlamlı HTTP durum kodlarıyla dönmesi gerektiğini burada pekiştirdim.

---

### Prompt 5 — Kayıt Doğrulama API Tasarımı
* **Tarih:** 2026-12-16
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** API'ye eklenen film veya dizinin gerçekten varlığını ve bilgilerini kontrol etmek için dış API yaklaşımını değerlendirmek.
* **Promptun Tam Metni:**
  > Eklemeye çalıştığımız filmin veya dizinin gerçekten varlığını doğrulamak için nası bir şey yapabiliriz
* **Alınan Yanıtın Özeti:** Anahtarsız açık API'ler (`TVMaze`, `Wikipedia`) ile API anahtarı gerektiren servislerin farkları ve dış servise bağımlı olmanın otomatik testlerdeki riskleri anlatıldı.
* **Karar ve Gerekçesi:** **Değiştirerek değerlendirdim.** BPR281 REST API projesinde *"dış servis zorunlu değildir"* kuralına ve otomatik testlerin kararlı çalışmasına uyum sağlamak için saf, dış bağımlılığı olmayan yerel SQLite doğrulaması tercih ettim.

---

### Prompt 6 — API Kısmını Ayrı Bir Python Ödev Projesine Ayırma (BPR281)
* **Tarih:** 2026-12-28
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Web sitesindeki API mantığını çıkarıp BPR281 Python Programlama final yönergesine %100 uyan ayrı bir REST API projesi (`SMDblogAPI`) oluşturmak.
* **Promptun Tam Metni:**
  > şimdi phyton ile kodlama ödevi için sitenin apı kısmını çekip yapıca bana ayrı bir phyton kodlama dosyası açıp apı yı oraya aktar
* **Alınan Yanıtın Özeti:** `C:\Users\drkso\Desktop\SMDblogAPI` klasörü açıldı; `schema.sql`, `db.py` (ayrı SQLite CRUD katmanı), `app.py` (`create_app` fabrikası, tam CRUD endpoint'leri, doğrulama, JSON hata yöneticileri), `tests/test_api.py` (geçici `tmp_path` test DB'li 13 `pytest` testi), `requirements.txt`, `.gitignore` ve `README.md` oluşturuldu. Tüm 13 test geçti.
* **Karar ve Gerekçesi:** **Kabul ettim.** Böylece hem iki dersin projeleri birbirine karışmadı hem de `db.py` + `app.py` + `tests/` ayrımıyla BPR281 rubriğine tam uyumlu bir yapı ortaya çıktı.

---

### Prompt 7 — Yerel Çalıştırma, Ekran Görüntüleri ve Not Belgeleri
* **Tarih:** 2026-12-28
* **Kullanılan Araç:** Google Antigravity
* **Amaç:** Her API özelliğinin yerel sunucuda gerçekten çalıştığını ekran görüntüleriyle kanıtlamak, `TEST_NOTLARI.md` ve `AI_NOTLARI.md` belgelerini hazırlamak.
* **Promptun Tam Metni:**
  > ekran görüntülerini local olarak çalıştırıp her eklediğimiz apı özelliği için ayrı ayrı çalıştığını al test notlarına da yaz
  >
  > aı notlarına apı hakkında her kullandığın promtum yaz
* **Alınan Yanıtın Özeti:** Yerel geçici Flask sunucusuna gerçek HTTP istekleri (`GET /`, `POST 201`, `400`, `404`, `GET` liste + `?q=` arama, `PUT 200`, `DELETE 204`) gönderilip `pytest -v` çıktısıyla birlikte 8 kanıt ekran görüntüsü `screenshots/` klasörüne kaydedildi; `TEST_NOTLARI.md` ve `AI_NOTLARI.md` dosyaları oluşturuldu.
* **Karar ve Gerekçesi:** **Kabul ettim.** Her endpoint ve hata durumu canlı çıktı ile doğrulandığı için teslim raporunda kanıt sorunu kalmadı.

---

## 2. Kendi Sözlerimle 2 Kod Açıklaması

### Açıklama 1 — Bir Route Fonksiyonunun İsteği Nasıl İşlediği (`app.py`)
* **Dosya Adı:** `app.py` (`icerik_ekle`)
* **Kod Parçası:**
  ```python
  @app.route("/api/icerikler", methods=["POST"])
  def icerik_ekle():
      veri = request.get_json(silent=True)
      if not isinstance(veri, dict):
          return jsonify({"hata": "Geçerli bir JSON gövdesi gönderilmelidir."}), 400

      temiz_veri, hata = dogrula_icerik(veri)
      if hata:
          return jsonify({"hata": hata}), 400

      yeni_kayit = db.ekle(app.config["DB_PATH"], temiz_veri)
      return jsonify(yeni_kayit), 201
  ```
* **Kendi Sözlerimle Açıklama:**
  Bu route `/api/icerikler` adresine gelen `POST` isteklerini karşılar. Önce gelen gövdeyi JSON olarak okur; JSON bozuksa ya da sözlük değilse `400` hatası döndürür. Sonra `dogrula_icerik` ile zorunlu alanları ve puan sınırlarını kontrol eder, hata varsa yine `400` verir. Her şey doğruysa `db.ekle` ile kaydı SQLite'a yazar ve yeni oluşan kaydı `201 Created` koduyla geri döndürür.

### Açıklama 2 — Doğrulama Koşulu ve SQL Arama Sorgusu (`app.py` & `db.py`)
* **Dosya Adı:** `app.py` (`_puan_dogrula`) ve `db.py` (`listele`)
* **Kod Parçası:**
  ```python
  # app.py
  if isinstance(deger, bool) or not isinstance(deger, (int, float)):
      return None, f"'{alan_adi}' sayısal bir değer olmalıdır."
  if puan < 0.0 or puan > 10.0:
      return None, f"'{alan_adi}' 0.0 ile 10.0 arasında olmalıdır."

  # db.py
  rows = conn.execute(
      "SELECT id, baslik, tur, aciklama, imdb_puani, kisisel_puan, olusturma "
      "FROM icerik WHERE LOWER(baslik) LIKE LOWER(?) ORDER BY id ASC",
      (f"%{arama}%",),
  ).fetchall()
  ```
* **Kendi Sözlerimle Açıklama:**
  İlk kontrol `imdb_puani` ve `kisisel_puan` alanlarının gerçekten sayı olup olmadığını (`True`/`False` dahil yanlış tipleri reddederek) ve `0.0–10.0` arasında kalıp kalmadığını kontrol eder. Altındaki SQL sorgusu ise `?q=` aramasında hem sütunu hem aranan metni `LOWER(...)` ile küçülterek büyük/küçük harf duyarsız arama yapar; `?` yer tutucusu kullandığı için SQL injection saldırılarına karşı da güvenlidir.
