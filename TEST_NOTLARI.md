# TEST_NOTLARI.md — SMDblogs Film/Dizi REST API Test Sonuçları

Bu belge, **BPR281 – Python Programlama Final Projesi** kapsamında geliştirilen **SMDblogs Film/Dizi REST API** uygulamasının zorunlu **T1–T10** test senaryolarını, ek doğrulama testlerini ve gerçek `pytest -v` çıktısını içerir.

* **Test Ortamı:** Windows 11, Python 3.9.13, Flask 3.1.3, pytest 8.4.2, SQLite (testlerde gerçek veriden ayrı `tmp_path` geçici test veritabanı)
* **Test Tarihi:** 28 Aralık 2026
* **Toplam Otomatik Test:** 13 (`13 passed in 0.60s`)

---

## 1. Zorunlu Test Tablosu (T1–T10)

| No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Karar | Ekran Görüntüsü |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T1** | Veri yokken `GET /api/icerikler` | `200` ve boş dizi (`[]`) | `200 OK`, `Content-Type: application/json`, gövde `[]` | **Geçti** | `screenshots/05_pytest_ciktisi.png` |
| **T2** | Geçerli film/dizi kaydı (`Dark`) ile `POST /api/icerikler` | `201`; yanıtta `id` ve kayıt bilgisi | `201 Created`, yanıtta `id: 1`, `baslik`, `tur`, `aciklama`, `imdb_puani`, `kisisel_puan`, `olusturma` döndü | **Geçti** | `screenshots/02_post_201_yeni_kayit.png` |
| **T3** | `POST /api/icerikler` isteğinde `baslik` alanını çıkarın | `400` ve JSON hata mesajı | `400 Bad Request`, `{"hata": "'baslik' alanı zorunludur ve metin olmalıdır."}` | **Geçti** | `screenshots/03_hata_400_dogrulama.png` |
| **T4** | `GET /api/icerikler/9999` | `404` | `404 Not Found`, `{"hata": "Kayıt bulunamadı."}` | **Geçti** | `screenshots/04_hata_404_bulunamadi.png` |
| **T5** | `PUT /api/icerikler/<id>` ile alanları değiştirin, sonra `GET` yapın | `200`; değişiklik `GET` yanıtında görünür | `200 OK`; sonraki `GET` isteğinde `tur` ve `kisisel_puan` güncel haliyle döndü | **Geçti** | `screenshots/07_put_200_guncelleme.png` |
| **T6** | `DELETE /api/icerikler/<id>` yapın, sonra aynı `id` ile `GET` gönderin | `DELETE` `204`; sonraki `GET` `404` | `DELETE` `204 No Content`, sonraki `GET` `404 Not Found` (`{"hata": "Kayıt bulunamadı."}`) | **Geçti** | `screenshots/08_delete_204_ve_sonraki_404.png` |
| **T7** | `?q=dArK` ile başlığın bir parçasını gönderin (büyük/küçük harf karıştırarak) | Yalnızca eşleşen kayıtlar döner | `200 OK`; 2 kayıttan yalnızca `Dark` döndü (`?q=   ` boşken tümü döndü) | **Geçti** | `screenshots/06_get_liste_ve_arama_q.png` |
| **T8** | Sunucuyu durdurup yeniden başlatın, `GET` isteği gönderin | Önceki kayıtlar korunur | Yeni `create_app(db_path)` örneği başlatıldığında önceki `Dark` kaydı SQLite'tan geri geldi | **Geçti** | `screenshots/05_pytest_ciktisi.png` |
| **T9** | Bozuk JSON gövdesiyle (`{bozuk json`) `POST` isteği gönderin | `400` | `400 Bad Request`, `{"hata": "Geçerli bir JSON gövdesi gönderilmelidir."}` | **Geçti** | `screenshots/03_hata_400_dogrulama.png` |
| **T10** | `GET /` | `200`; API adı ve endpoint listesi | `200 OK`, `api_adi: "SMDblogs Film/Dizi REST API"` ve 6 endpoint'li liste döndü | **Geçti** | `screenshots/01_get_kok_ana_ekran.png` |

---

## 2. Ek Doğrulama ve Hata Yönetimi Testleri (T11–T13)

| No | Test Senaryosu | Beklenen Sonuç | Gerçekleşen Sonuç | Karar | Ekran Görüntüsü |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T11** | `imdb_puani: 15` (0–10 aralığı dışı) ile `POST` | `400` ve JSON hata | `400 Bad Request` (`imdb_puani` aralık uyarısı) | **Geçti** | `screenshots/05_pytest_ciktisi.png` |
| **T12** | 201 karakterlik `baslik` ile `POST` | `400` ve JSON hata | `400 Bad Request` (`200` karakter sınırı uyarısı) | **Geçti** | `screenshots/05_pytest_ciktisi.png` |
| **T13** | Var olmayan ID (`9999`) ile `PUT` ve `DELETE` | Her ikisi de `404` ve JSON hata | `PUT` `404`, `DELETE` `404` | **Geçti** | `screenshots/05_pytest_ciktisi.png` |

---

## 3. Gerçek `pytest -v` Çıktısı

Ekran görüntüsü: `screenshots/05_pytest_ciktisi.png`

```text
============================= test session starts =============================
platform win32 -- Python 3.9.13, pytest-8.4.2, pluggy-1.6.0 -- C:\Users\drkso\Desktop\SMDblogAPI\venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\drkso\Desktop\SMDblogAPI
collecting ... collected 13 items

tests/test_api.py::test_t1_bos_liste PASSED                              [  7%]
tests/test_api.py::test_t2_post_gecerli PASSED                           [ 15%]
tests/test_api.py::test_t3_post_baslik_eksik PASSED                      [ 23%]
tests/test_api.py::test_t4_get_olmayan_id PASSED                         [ 30%]
tests/test_api.py::test_t5_put_guncelle_ve_get PASSED                    [ 38%]
tests/test_api.py::test_t6_delete_ve_sonraki_get PASSED                  [ 46%]
tests/test_api.py::test_t7_arama_buyuk_kucuk_harf PASSED                 [ 53%]
tests/test_api.py::test_t8_yeniden_baslatma_kalicilik PASSED             [ 61%]
tests/test_api.py::test_t9_bozuk_json PASSED                             [ 69%]
tests/test_api.py::test_t10_ana_ekran_get_kok PASSED                     [ 76%]
tests/test_api.py::test_gecersiz_imdb_puani_400 PASSED                   [ 84%]
tests/test_api.py::test_baslik_200_karakter_siniri_400 PASSED            [ 92%]
tests/test_api.py::test_put_ve_delete_olmayan_id_404 PASSED              [100%]

============================= 13 passed in 0.60s ==============================
```
