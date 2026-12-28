import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app


@pytest.fixture
def test_db_path(tmp_path):
    """Her test için gerçek veritabanından tamamen ayrı geçici bir SQLite dosyası üretir."""
    return str(tmp_path / "test_api.db")


@pytest.fixture
def client(test_db_path):
    app = create_app(db_path=test_db_path)
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


ORNEK_KAYIT = {
    "baslik": "Dark",
    "tur": "Gizem / Bilim Kurgu · Dizi",
    "aciklama": "Zaman yolculuğunu çok tutarlı işleyen sürükleyici bir Alman dizisi.",
    "imdb_puani": 8.7,
    "kisisel_puan": 9.5,
}


def test_t1_bos_liste(client):
    """T1: Veri yokken GET /api/icerikler -> 200 ve boş dizi."""
    yanit = client.get("/api/icerikler")
    assert yanit.status_code == 200
    assert yanit.is_json
    assert yanit.get_json() == []


def test_t2_post_gecerli(client):
    """T2: Geçerli kayıt ile POST /api/icerikler -> 201 ve yanıtta id ile alanlar."""
    yanit = client.post("/api/icerikler", json=ORNEK_KAYIT)
    assert yanit.status_code == 201
    veri = yanit.get_json()
    assert isinstance(veri["id"], int)
    assert veri["baslik"] == "Dark"
    assert veri["tur"] == ORNEK_KAYIT["tur"]
    assert veri["imdb_puani"] == 8.7
    assert veri["kisisel_puan"] == 9.5
    assert "olusturma" in veri


def test_t3_post_baslik_eksik(client):
    """T3: POST'ta baslik alanını çıkarın -> 400 ve JSON hata mesajı."""
    eksik = dict(ORNEK_KAYIT)
    del eksik["baslik"]
    yanit = client.post("/api/icerikler", json=eksik)
    assert yanit.status_code == 400
    assert yanit.is_json
    assert "hata" in yanit.get_json()


def test_t4_get_olmayan_id(client):
    """T4: GET /api/icerikler/9999 -> 404 ve JSON hata."""
    yanit = client.get("/api/icerikler/9999")
    assert yanit.status_code == 404
    assert yanit.is_json
    assert "hata" in yanit.get_json()


def test_t5_put_guncelle_ve_get(client):
    """T5: PUT ile alanları değiştirin, sonra GET yapın -> 200 ve değişiklik görünür."""
    olustur = client.post("/api/icerikler", json=ORNEK_KAYIT)
    yeni_id = olustur.get_json()["id"]

    guncelle = client.put(
        f"/api/icerikler/{yeni_id}",
        json={"tur": "Bilim Kurgu · Dizi · 3 Sezon", "kisisel_puan": 10.0},
    )
    assert guncelle.status_code == 200
    assert guncelle.get_json()["tur"] == "Bilim Kurgu · Dizi · 3 Sezon"
    assert guncelle.get_json()["kisisel_puan"] == 10.0

    tekrar = client.get(f"/api/icerikler/{yeni_id}")
    assert tekrar.status_code == 200
    assert tekrar.get_json()["tur"] == "Bilim Kurgu · Dizi · 3 Sezon"
    assert tekrar.get_json()["baslik"] == "Dark"


def test_t6_delete_ve_sonraki_get(client):
    """T6: DELETE yapın, sonra aynı id ile GET isteği gönderin -> 204 ve sonra 404."""
    olustur = client.post("/api/icerikler", json=ORNEK_KAYIT)
    yeni_id = olustur.get_json()["id"]

    sil_yanit = client.delete(f"/api/icerikler/{yeni_id}")
    assert sil_yanit.status_code == 204

    sonraki = client.get(f"/api/icerikler/{yeni_id}")
    assert sonraki.status_code == 404
    assert "hata" in sonraki.get_json()


def test_t7_arama_buyuk_kucuk_harf(client):
    """T7: ?q= ile büyük/küçük harf duyarsız arama ve boş q'da tüm kayıtlar."""
    client.post("/api/icerikler", json=ORNEK_KAYIT)
    client.post(
        "/api/icerikler",
        json={
            "baslik": "Interstellar",
            "tur": "Bilim Kurgu · Film",
            "aciklama": "Zaman ve baba-kız bağı üzerine başyapıt.",
            "imdb_puani": 8.7,
            "kisisel_puan": 9.5,
        },
    )

    eslesen = client.get("/api/icerikler?q=dArK")
    assert eslesen.status_code == 200
    liste = eslesen.get_json()
    assert len(liste) == 1
    assert liste[0]["baslik"] == "Dark"

    bos_q = client.get("/api/icerikler?q=   ")
    assert bos_q.status_code == 200
    assert len(bos_q.get_json()) == 2


def test_t8_yeniden_baslatma_kalicilik(test_db_path):
    """T8: Uygulama yeniden başlatıldığında (yeni create_app) önceki kayıtlar SQLite'tan gelir."""
    ilk_app = create_app(db_path=test_db_path)
    with ilk_app.test_client() as c1:
        olustur = c1.post("/api/icerikler", json=ORNEK_KAYIT)
        assert olustur.status_code == 201

    ikinci_app = create_app(db_path=test_db_path)
    with ikinci_app.test_client() as c2:
        liste = c2.get("/api/icerikler")
        assert liste.status_code == 200
        kayitlar = liste.get_json()
        assert len(kayitlar) == 1
        assert kayitlar[0]["baslik"] == "Dark"


def test_t9_bozuk_json(client):
    """T9: Bozuk JSON gövdesiyle POST isteği -> 400 ve JSON hata."""
    yanit = client.post(
        "/api/icerikler",
        data="{bozuk json",
        content_type="application/json",
    )
    assert yanit.status_code == 400
    assert yanit.is_json
    assert "hata" in yanit.get_json()


def test_t10_ana_ekran_get_kok(client):
    """T10: GET / -> 200; API adı ve endpoint listesi."""
    yanit = client.get("/")
    assert yanit.status_code == 200
    veri = yanit.get_json()
    assert "SMDblogs" in veri["api_adi"]
    assert isinstance(veri["endpointler"], list)
    assert len(veri["endpointler"]) >= 6


def test_gecersiz_imdb_puani_400(client):
    """Doğrulama: 0–10 dışındaki imdb_puani -> 400."""
    hatali = dict(ORNEK_KAYIT, imdb_puani=15)
    yanit = client.post("/api/icerikler", json=hatali)
    assert yanit.status_code == 400
    assert "imdb_puani" in yanit.get_json()["hata"]


def test_baslik_200_karakter_siniri_400(client):
    """Doğrulama: 200 karakteri aşan başlık -> 400."""
    hatali = dict(ORNEK_KAYIT, baslik="a" * 201)
    yanit = client.post("/api/icerikler", json=hatali)
    assert yanit.status_code == 400
    assert "200" in yanit.get_json()["hata"]


def test_put_ve_delete_olmayan_id_404(client):
    """Hata yönetimi: Var olmayan ID ile PUT ve DELETE -> 404."""
    put_yanit = client.put("/api/icerikler/9999", json={"baslik": "Deneme"})
    assert put_yanit.status_code == 404
    assert "hata" in put_yanit.get_json()

    del_yanit = client.delete("/api/icerikler/9999")
    assert del_yanit.status_code == 404
    assert "hata" in del_yanit.get_json()
