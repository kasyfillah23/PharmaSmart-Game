import random
from collections import deque


class Apotek:
    """Mengelola status bisnis apotek dan nampan obat yang dibawa apoteker (Encapsulation)."""

    def __init__(self, koin_awal: int = 0, reputasi_awal: int = 3):
        self.__koin = koin_awal
        self.__reputasi = reputasi_awal
        self.__max_reputasi = reputasi_awal
        self.__pasien_dilayani = 0
        self.__nampan = []  # List obat yang dibawa apoteker

    def get_koin(self):
        return self.__koin

    def get_reputasi(self):
        return self.__reputasi

    def get_max_reputasi(self):
        return self.__max_reputasi

    def get_pasien_dilayani(self):
        return self.__pasien_dilayani

    def get_nampan(self):
        return self.__nampan

    def tambah_ke_nampan(self, obat):
        """Menaruh 1 obat ke keranjang/nampan jika stok tersedia."""
        if len(self.__nampan) >= 4:
            return False
        if not obat.kurangi_stok(1):
            return False
        self.__nampan.append(obat)
        return True

    def reset_nampan(self, kembalikan_stok: bool = True):
        """Mengosongkan nampan. Jika dibuang di tempat retur, stok tidak kembali."""
        if kembalikan_stok:
            for item in self.__nampan:
                item.tambah_stok(1)
        had_items = len(self.__nampan) > 0
        self.__nampan.clear()
        return had_items

    def proses_pelayanan(self, tepat_resep: bool, cepat: bool):
        """Menghitung koin, bonus kilat (Rush Tip), dan reputasi."""
        self.__pasien_dilayani += 1
        koin_didapat = 0
        if tepat_resep:
            koin_didapat = 50 + (25 if cepat else 0)
            self.__koin += koin_didapat
        else:
            self.__reputasi = max(0, self.__reputasi - 1)
        return koin_didapat

    def pasien_kabur(self):
        """Penalti jika bar kesabaran pasien habis sebelum selesai dilayani."""
        self.__reputasi = max(0, self.__reputasi - 1)

    def is_game_over(self):
        return self.__reputasi <= 0

    def reset(self):
        self.__koin = 0
        self.__reputasi = self.__max_reputasi
        self.__pasien_dilayani = 0
        self.__nampan.clear()


class Pasien:
    """Kelas dasar pasien dengan bar kesabaran (Diner Dash mechanic)."""

    def __init__(self, nama: str, umur: int, keluhan: str, resep: dict, kesabaran_maks: float = 65.0):
        self.__nama = nama.strip()
        self.__umur = umur
        self.__keluhan = keluhan.strip()
        self.__resep = resep
        self.__max_kesabaran = kesabaran_maks
        self.__kesabaran = kesabaran_maks

    def get_nama(self):
        return self.__nama

    def get_umur(self):
        return self.__umur

    def get_keluhan(self):
        return self.__keluhan

    def get_resep(self):
        return self.__resep

    def get_rasio_kesabaran(self):
        return max(0.0, self.__kesabaran / self.__max_kesabaran)

    def kurangi_kesabaran(self, dt: float):
        self.__kesabaran = max(0.0, self.__kesabaran - (self.laju_kesabaran() * dt))

    def is_kabur(self):
        return self.__kesabaran <= 0

    def get_kategori_umur(self):
        if self.__umur < 17:
            return "Anak"
        elif self.__umur >= 60:
            return "Lansia"
        return "Dewasa"

    # --- POLYMORPHISM METHODS ---
    def laju_kesabaran(self):
        return 1.0

    def ambil_dosis(self):
        return "Dosis standar sesuai resep."

    def evaluasi_resep(self, nampan: list):
        """Memvalidasi apakah obat di nampan sama persis dengan resep dokter."""
        diberikan = {}
        for obat in nampan:
            nama = obat.get_nama_obat()
            diberikan[nama] = diberikan.get(nama, 0) + 1

        if diberikan == self.__resep:
            return True, "RESEP AKURAT! Pasien sembuh & puas."
        return False, "RESEP KELIRU! Obat atau jumlah tidak sesuai."


class PasienAnak(Pasien):
    def laju_kesabaran(self):
        return 1.35  # Anak lebih cepat rewel

    def ambil_dosis(self):
        return "Takaran Anak (50% Dosis Standar)"


class PasienDewasa(Pasien):
    def laju_kesabaran(self):
        return 1.0

    def ambil_dosis(self):
        return "Takaran Dewasa (100% Dosis Penuh)"


class PasienLansia(Pasien):
    def laju_kesabaran(self):
        return 0.75  # Lansia lebih sabar menunggu

    def ambil_dosis(self):
        return "Takaran Geriatri (75% Dosis + Pantau Tensi)"


class Obat:
    """Kelas dasar obat dengan stok terenkapsulasi."""

    def __init__(self, nama_obat: str, stok: int, harga: int, icon_key: str, warna: tuple):
        self.__nama_obat = nama_obat.strip()
        self.__stok = stok
        self.__harga = harga
        self.__icon_key = icon_key
        self.__warna = warna

    def get_nama_obat(self):
        return self.__nama_obat

    def get_stok(self):
        return self.__stok

    def get_harga(self):
        return self.__harga

    def get_icon_key(self):
        return self.__icon_key

    def get_warna(self):
        return self.__warna

    def kurangi_stok(self, jumlah: int = 1):
        if self.__stok >= jumlah > 0:
            self.__stok -= jumlah
            return True
        return False

    def tambah_stok(self, jumlah: int = 3):
        if jumlah > 0:
            self.__stok += jumlah
            return True
        return False

    def cara_minum(self):
        """Polymorphism: di-override oleh class turunan."""
        return "Gunakan sesuai petunjuk kemasan."


class ObatTablet(Obat):
    def cara_minum(self):
        return "Tablet: Diminum sesudah makan dengan air putih."


class ObatSirup(Obat):
    def cara_minum(self):
        return "Sirup: Kocok dahulu, gunakan sendok takar."


class ObatKapsul(Obat):
    def cara_minum(self):
        return "Kapsul: Telan utuh dengan air, jangan dibuka."


# --- ANTREAN FIFO (DEQUE) & POOL KARAKTER ---
antrean_pasien = deque()

POOL_KARAKTER = [
    ("Raras", 20),        # Dewasa
    ("Budi", 9),          # Anak
    ("Siti", 25),         # Dewasa
    ("Dimas", 19),        # Dewasa
    ("Nadia", 24),        # Dewasa
    ("Pak Hendra", 62),   # Lansia
    ("Bu Ratna", 45),     # Dewasa
    ("Alya", 11),         # Anak
    ("Fajar", 22),        # Dewasa
    ("Eyang Putri", 68),  # Lansia
    ("Raka", 10),         # Anak
    ("Tari", 23),         # Dewasa
]

POOL_KASUS = [
    ("Demam & Sakit Kepala", {"Paracetamol": 1}),
    ("Batuk Berdahak", {"OBH Combi": 1}),
    ("Radang & Infeksi", {"Amoxicillin": 1, "Paracetamol": 1}),
    ("Maag & Asam Lambung", {"Antasida": 2}),
    ("Alergi & Gatal Kulit", {"Cetirizine": 1}),
    ("Demam Tinggi Anak", {"Sanmol Sirup": 1}),
    ("Flu & Alergi Berat", {"Sanmol Sirup": 1, "Cetirizine": 1}),
    ("Infeksi Tenggorokan", {"Amoxicillin": 2}),
]


def tambah_antrean(pasien: Pasien):
    if isinstance(pasien, Pasien):
        antrean_pasien.append(pasien)


def panggil_antrean():
    return antrean_pasien.popleft() if antrean_pasien else None


def buat_pasien_acak():
    nama, umur = random.choice(POOL_KARAKTER)
    keluhan, resep = random.choice(POOL_KASUS)

    if umur < 17:
        return PasienAnak(nama, umur, keluhan, resep.copy(), kesabaran_maks=65.0)
    elif umur >= 60:
        return PasienLansia(nama, umur, keluhan, resep.copy(), kesabaran_maks=72.0)
    return PasienDewasa(nama, umur, keluhan, resep.copy(), kesabaran_maks=70.0)


def inisialisasi_data_game():
    antrean_pasien.clear()

    daftar_obat = [
        ObatTablet("Paracetamol", 4, 10000, "paracetamol.png", (59, 130, 246)),
        ObatSirup("Sanmol Sirup", 3, 18000, "sanmol.png", (245, 158, 11)),
        ObatSirup("OBH Combi", 3, 20000, "obh.png", (217, 119, 6)),
        ObatKapsul("Amoxicillin", 4, 25000, "amoxicillin.png", (239, 68, 68)),
        ObatTablet("Antasida", 5, 12000, "antasida.png", (16, 185, 129)),
        ObatKapsul("Cetirizine", 3, 15000, "cetirizine.png", (139, 92, 246)),
    ]

    tambah_antrean(PasienDewasa("Raras", 20, "Radang & Infeksi", {"Amoxicillin": 1, "Paracetamol": 1}, 70.0))
    tambah_antrean(PasienAnak("Budi", 9, "Demam Tinggi", {"Sanmol Sirup": 1}, 65.0))

    return daftar_obat