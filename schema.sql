CREATE TABLE IF NOT EXISTS icerik (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik TEXT NOT NULL,
    tur TEXT NOT NULL,
    aciklama TEXT NOT NULL,
    imdb_puani REAL,
    kisisel_puan REAL,
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);
