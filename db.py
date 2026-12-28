import os
import sqlite3
from typing import Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "data", "api.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """SQLite veritabanına bağlanır ve satırları sözlük benzeri Row olarak döndürür."""
    path = db_path or DEFAULT_DB_PATH
    parent_dir = os.path.dirname(path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    """schema.sql dosyasını çalıştırarak icerik tablosunun hazır olduğundan emin olur."""
    conn = get_connection(db_path)
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()


def listele(db_path: Optional[str] = None, q: Optional[str] = None) -> List[Dict]:
    """Tüm kayıtları veya başlıkta aranan (büyük/küçük harf duyarsız) kayıtları döndürür."""
    arama = (q or "").strip()
    conn = get_connection(db_path)
    try:
        if arama:
            rows = conn.execute(
                "SELECT id, baslik, tur, aciklama, imdb_puani, kisisel_puan, olusturma "
                "FROM icerik WHERE LOWER(baslik) LIKE LOWER(?) ORDER BY id ASC",
                (f"%{arama}%",),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, baslik, tur, aciklama, imdb_puani, kisisel_puan, olusturma "
                "FROM icerik ORDER BY id ASC"
            ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def tek_getir(db_path: Optional[str], icerik_id: int) -> Optional[Dict]:
    """Belirtilen ID'ye sahip tek kaydı döndürür; kayıt yoksa None döner."""
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT id, baslik, tur, aciklama, imdb_puani, kisisel_puan, olusturma "
            "FROM icerik WHERE id = ?",
            (icerik_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def ekle(db_path: Optional[str], veri: Dict) -> Dict:
    """Yeni bir film/dizi kaydı ekler ve oluşturulan kaydı döndürür."""
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO icerik (baslik, tur, aciklama, imdb_puani, kisisel_puan) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                veri["baslik"],
                veri["tur"],
                veri["aciklama"],
                veri.get("imdb_puani"),
                veri.get("kisisel_puan"),
            ),
        )
        conn.commit()
        yeni = conn.execute(
            "SELECT id, baslik, tur, aciklama, imdb_puani, kisisel_puan, olusturma "
            "FROM icerik WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return dict(yeni)
    finally:
        conn.close()


def guncelle(db_path: Optional[str], icerik_id: int, veri: Dict) -> Optional[Dict]:
    """Mevcut kaydı günceller ve güncel halini döndürür; kayıt yoksa None döner."""
    conn = get_connection(db_path)
    try:
        mevcut = conn.execute(
            "SELECT id FROM icerik WHERE id = ?",
            (icerik_id,),
        ).fetchone()
        if not mevcut:
            return None

        conn.execute(
            "UPDATE icerik "
            "SET baslik = ?, tur = ?, aciklama = ?, imdb_puani = ?, kisisel_puan = ? "
            "WHERE id = ?",
            (
                veri["baslik"],
                veri["tur"],
                veri["aciklama"],
                veri.get("imdb_puani"),
                veri.get("kisisel_puan"),
                icerik_id,
            ),
        )
        conn.commit()
        guncel = conn.execute(
            "SELECT id, baslik, tur, aciklama, imdb_puani, kisisel_puan, olusturma "
            "FROM icerik WHERE id = ?",
            (icerik_id,),
        ).fetchone()
        return dict(guncel)
    finally:
        conn.close()


def sil(db_path: Optional[str], icerik_id: int) -> bool:
    """Belirtilen ID'li kaydı siler; kayıt silindiyse True, bulunamadıysa False döner."""
    conn = get_connection(db_path)
    try:
        cur = conn.execute("DELETE FROM icerik WHERE id = ?", (icerik_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()
