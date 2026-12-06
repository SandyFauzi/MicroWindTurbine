"""Program utama simulasi paper "Optimisasi Momen Inersia Rotor untuk Mempercepat
Respons Poros Turbin Angin Mikro pada Angin Lemah" (Kelompok 4, Fisika Instrumentasi).

Menjalankan seluruh perhitungan di folder src dan mencetak semua angka yang dipakai pada paper.

Jalankan dari folder utama repositori:
    python main.py
Membutuhkan: numpy dan scipy.
"""

import pathlib
import sys

# Modul perhitungan berada di folder src dan saling mengimpor dengan nama modulnya langsung.
FOLDER_SRC = pathlib.Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(FOLDER_SRC))

from respons_poros import hitung_semua_respons
from ringkasan import (
    cetak_dinamika_tambahan,
    cetak_fungsi_alih,
    cetak_ringkasan,
    hitung_dinamika_tambahan,
)


def main():
    cetak_ringkasan()

    hasil_respons = hitung_semua_respons()
    cetak_fungsi_alih(hasil_respons)

    dinamika = hitung_dinamika_tambahan()
    cetak_dinamika_tambahan(dinamika)


if __name__ == "__main__":
    main()
