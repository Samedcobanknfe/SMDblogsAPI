from typing import Dict, Optional, Tuple
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

import db


def _puan_dogrula(deger, alan_adi: str) -> Tuple[Optional[float], Optional[str]]:
    """İsteğe bağlı puan alanının 0.0–10.0 aralığında sayısal bir değer olduğunu doğrular."""
    if deger is None:
        return None, None
    if isinstance(deger, bool) or not isinstance(deger, (int, float)):
        return None, f"'{alan_adi}' sayısal bir değer olmalıdır."
    puan = float(deger)
    if puan < 0.0 or puan > 10.0:
        return None, f"'{alan_adi}' 0.0 ile 10.0 arasında olmalıdır."
    return puan, None


def dogrula_icerik(veri: Dict, mevcut: Optional[Dict] = None) -> Tuple[Optional[Dict], Optional[str]]:
    """POST (tam) ve PUT (kısmi/tam) gövdelerini kurallara göre doğrular."""
    kaynak = dict(mevcut) if mevcut else {}

    if "baslik" in veri or mevcut is None:
        ham_baslik = veri.get("baslik")
        if not isinstance(ham_baslik, str):
            return None, "'baslik' alanı zorunludur ve metin olmalıdır."
        baslik = ham_baslik.strip()
        if not baslik:
            return None, "'baslik' alanı boş bırakılamaz."
        if len(baslik) > 200:
            return None, "'baslik' alanı en fazla 200 karakter olabilir."
        kaynak["baslik"] = baslik

    if "tur" in veri or mevcut is None:
        ham_tur = veri.get("tur")
        if not isinstance(ham_tur, str):
            return None, "'tur' alanı zorunludur ve metin olmalıdır."
        tur = ham_tur.strip()
        if not tur:
            return None, "'tur' alanı boş bırakılamaz."
        if len(tur) > 100:
            return None, "'tur' alanı en fazla 100 karakter olabilir."
        kaynak["tur"] = tur

    if "aciklama" in veri or mevcut is None:
        ham_aciklama = veri.get("aciklama")
        if not isinstance(ham_aciklama, str):
            return None, "'aciklama' alanı zorunludur ve metin olmalıdır."
        aciklama = ham_aciklama.strip()
        if not aciklama:
            return None, "'aciklama' alanı boş bırakılamaz."
        kaynak["aciklama"] = aciklama

    if "imdb_puani" in veri:
        imdb_puani, hata = _puan_dogrula(veri.get("imdb_puani"), "imdb_puani")
        if hata:
            return None, hata
        kaynak["imdb_puani"] = imdb_puani
    elif mevcut is None:
        kaynak["imdb_puani"] = None

    if "kisisel_puan" in veri:
        kisisel_puan, hata = _puan_dogrula(veri.get("kisisel_puan"), "kisisel_puan")
        if hata:
            return None, hata
        kaynak["kisisel_puan"] = kisisel_puan
    elif mevcut is None:
        kaynak["kisisel_puan"] = None

    return kaynak, None


def create_app(db_path: Optional[str] = None) -> Flask:
    """Flask REST API uygulamasını ve rotalarını oluşturur."""
    app = Flask(__name__)
    aktif_db = db_path or db.DEFAULT_DB_PATH
    app.config["DB_PATH"] = aktif_db
    db.init_db(aktif_db)

    @app.route("/", methods=["GET"])
    def ana_ekran():
        """API tanıtımı ve kullanılabilir endpoint listesini JSON olarak döndürür."""
        return jsonify(
            {
                "api_adi": "SMDblogs Film/Dizi REST API",
                "aciklama": "Film ve dizi değerlendirmelerini SQLite üzerinde saklayan JSON tabanlı REST API.",
                "hedef_kullanici": "Ne izleyeceğine karar vermek ve film/dizi değerlendirmelerini programatik olarak yönetmek isteyen istemciler ve geliştiriciler.",
                "endpointler": [
                    {"yontem": "GET", "yol": "/", "aciklama": "API tanıtımı ve endpoint listesi"},
                    {"yontem": "GET", "yol": "/api/icerikler", "aciklama": "Tüm kayıtları listeler (?q= ile başlıkta arama)"},
                    {"yontem": "GET", "yol": "/api/icerikler/<id>", "aciklama": "Tek bir kaydı getirir"},
                    {"yontem": "POST", "yol": "/api/icerikler", "aciklama": "Yeni film/dizi değerlendirmesi ekler"},
                    {"yontem": "PUT", "yol": "/api/icerikler/<id>", "aciklama": "Mevcut kaydı günceller"},
                    {"yontem": "DELETE", "yol": "/api/icerikler/<id>", "aciklama": "Mevcut kaydı siler"},
                ],
            }
        ), 200

    @app.route("/api/icerikler", methods=["GET"])
    def icerikleri_listele():
        """Tüm kayıtları JSON dizisi olarak döndürür; ?q= verilirse başlıkta arar."""
        q = request.args.get("q")
        kayitlar = db.listele(app.config["DB_PATH"], q=q)
        return jsonify(kayitlar), 200

    @app.route("/api/icerikler/<int:icerik_id>", methods=["GET"])
    def icerik_getir(icerik_id: int):
        """ID ile tek bir kayıt döndürür; yoksa 404 verir."""
        kayit = db.tek_getir(app.config["DB_PATH"], icerik_id)
        if kayit is None:
            return jsonify({"hata": "Kayıt bulunamadı."}), 404
        return jsonify(kayit), 200

    @app.route("/api/icerikler", methods=["POST"])
    def icerik_ekle():
        """Yeni bir film/dizi değerlendirmesi oluşturur."""
        veri = request.get_json(silent=True)
        if not isinstance(veri, dict):
            return jsonify({"hata": "Geçerli bir JSON gövdesi gönderilmelidir."}), 400

        temiz_veri, hata = dogrula_icerik(veri)
        if hata:
            return jsonify({"hata": hata}), 400

        yeni_kayit = db.ekle(app.config["DB_PATH"], temiz_veri)
        return jsonify(yeni_kayit), 201

    @app.route("/api/icerikler/<int:icerik_id>", methods=["PUT"])
    def icerik_guncelle(icerik_id: int):
        """Mevcut bir kaydı günceller (kısmi veya tam JSON gövdesi desteklenir)."""
        veri = request.get_json(silent=True)
        if not isinstance(veri, dict):
            return jsonify({"hata": "Geçerli bir JSON gövdesi gönderilmelidir."}), 400

        mevcut = db.tek_getir(app.config["DB_PATH"], icerik_id)
        if mevcut is None:
            return jsonify({"hata": "Güncellenecek kayıt bulunamadı."}), 404

        temiz_veri, hata = dogrula_icerik(veri, mevcut=mevcut)
        if hata:
            return jsonify({"hata": hata}), 400

        guncel = db.guncelle(app.config["DB_PATH"], icerik_id, temiz_veri)
        return jsonify(guncel), 200

    @app.route("/api/icerikler/<int:icerik_id>", methods=["DELETE"])
    def icerik_sil(icerik_id: int):
        """Belirtilen ID'ye sahip kaydı siler."""
        silindi = db.sil(app.config["DB_PATH"], icerik_id)
        if not silindi:
            return jsonify({"hata": "Silinecek kayıt bulunamadı."}), 404
        return "", 204

    # --- JSON Hata Yöneticileri ---

    @app.errorhandler(400)
    def hata_400(_err):
        return jsonify({"hata": "Geçersiz istek."}), 400

    @app.errorhandler(404)
    def hata_404(_err):
        return jsonify({"hata": "İstenen kaynak bulunamadı."}), 404

    @app.errorhandler(405)
    def hata_405(_err):
        return jsonify({"hata": "Bu HTTP yöntemi desteklenmiyor."}), 405

    @app.errorhandler(500)
    def hata_500(_err):
        return jsonify({"hata": "Sunucu hatası oluştu."}), 500

    @app.errorhandler(HTTPException)
    def hata_genel(err: HTTPException):
        return jsonify({"hata": err.description or "HTTP hatası."}), err.code

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
