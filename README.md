# SMDblogs Film/Dizi REST API

**BPR281 – Python Programlama Final Projesi** kapsamında geliştirilen, film ve dizi değerlendirmelerini JSON formatında alıp döndüren, SQLite veritabanında kalıcı olarak saklayan ve `pytest` ile doğrulanan REST API.

**Hedef Kullanıcı:** Ne izleyeceğine karar vermek ve film/dizi değerlendirmelerini programatik olarak yönetmek isteyen istemciler ve geliştiriciler.

**GitHub Repository:** https://github.com/Samedcobanknfe/SMDblogsAPI

> **Bağlantılı Proje Notu:** Bu REST API'nin türetildiği kişisel web sitesi (BPR201) projesi: https://github.com/Samedcobanknfe/SMDblogs

## Proje Yapısı

```text
SMDblogAPI/
├── app.py              # Flask uygulaması ve REST API rotaları
├── db.py               # SQLite bağlantısı, şema kurulumu ve CRUD fonksiyonları
├── schema.sql          # SQLite veritabanı tablo şeması
├── requirements.txt    # Bağımlılıklar (Flask, pytest)
├── tests/
│   └── test_api.py     # T1–T10 ve doğrulama pytest testleri
├── screenshots/        # Rapor ve test ekran görüntüleri
├── README.md
├── AI_NOTLARI.md
└── TEST_NOTLARI.md
```

## Kurulum

1. Sanal ortam oluşturun ve etkinleştirin (Windows PowerShell):
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Bağımlılıkları yükleyin:
   ```powershell
   pip install -r requirements.txt
   ```

## Çalıştırma

```powershell
py app.py
```

Sunucu varsayılan olarak `http://127.0.0.1:5000` adresinde başlar ve `data/api.db` SQLite veritabanını otomatik oluşturur.

## Testleri Çalıştırma (`pytest`)

Testler gerçek veritabanından tamamen ayrı, geçici (`tmp_path`) bir test veritabanı üzerinde çalışır:

```powershell
pytest -v
```

## Endpoint Tablosu

| Yöntem | Yol | Açıklama | Başarı Kodu | Hata Kodları |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | API tanıtımı ve endpoint listesi | `200` | — |
| `GET` | `/api/icerikler` | Tüm kayıtları listeler (`?q=` ile başlıkta arama) | `200` | — |
| `GET` | `/api/icerikler/<id>` | Tek kayıt getirir | `200` | `404` |
| `POST` | `/api/icerikler` | Yeni kayıt oluşturur | `201` | `400` |
| `PUT` | `/api/icerikler/<id>` | Mevcut kaydı günceller | `200` | `400`, `404` |
| `DELETE` | `/api/icerikler/<id>` | Mevcut kaydı siler | `204` | `404` |

## Kaynak Modeli (`icerik`)

| Alan | Tür | Kural |
| :--- | :--- | :--- |
| `id` | `INTEGER` | Otomatik artan, birincil anahtar |
| `baslik` | `TEXT` | Zorunlu, boş olamaz, en fazla 200 karakter |
| `tur` | `TEXT` | Zorunlu, boş olamaz, en fazla 100 karakter |
| `aciklama` | `TEXT` | Zorunlu, boş olamaz |
| `imdb_puani` | `REAL` | İsteğe bağlı; `0.0` ile `10.0` arasında |
| `kisisel_puan` | `REAL` | İsteğe bağlı; `0.0` ile `10.0` arasında |
| `olusturma` | `TEXT` | Otomatik zaman damgası |
