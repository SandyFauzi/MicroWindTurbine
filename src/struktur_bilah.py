"""Batas kekuatan dan kekakuan bilah pada beban ekstrem, serta J bilah terkecil yang aman.

Tegangan lentur takseimbang, elemen hingga balok Euler-Bernoulli untuk lendutan dan frekuensi
lentur pertama, lalu rasio massa jenis terkecil yang masih memenuhi faktor keamanan 2.
"""

import math

import numpy as np
from scipy import linalg
from scipy import optimize

from parameter import (
    JARI_PANGKAL_PROFIL,
    JARI_ROTOR,
    JUMLAH_BILAH,
    LEBAR_ELEMEN,
    LUAS,
    POSISI_SUMBU_PUNTIR,
    RHO,
    RHO_KAYU,
)
from geometri_bilah import (
    J_BILAH_KAYU,
    STASIUN,
    profil_naca44,
)


# Bilah teroptimasi memiliki bentuk luar yang sama dengan bilah acuan, tetapi dibuat dari bahan
# pejal yang massa jenisnya k kali kayu acuan, sehingga J_bilah = k J_acuan. Bahan ini diandaikan
# memiliki kekuatan spesifik dan kekakuan spesifik yang sama dengan kayu acuan:
#     σ_u = k · 89 MPa,  E = k · 13 500 MPa  (Hosman 2012, subbab 7.3, Oregon pine).
# Beban ekstrem: angin 11 m/s (kecepatan pengenal turbin ini, Hosman 2012 subbab 5) pada sudut
# yaw nol, yaitu keadaan yang dalam operasi normal dicegah oleh sistem furling, dengan koefisien
# gaya dorong terbesar pada kurva C_T-λ rotor HP hasil hitung Hosman (2012, Gambar 9.2,
# Re = 210 000): C_T = 1,133 pada λ = 8.
# Gaya dorong dibagi rata per luas anulus (dT/dr ∝ r) pada bagian berprofil. Gaya tangensial
# aerodinamik diambil dari batas Betz (C_p = 16/27) sebagai batas atas, dan berat bilah diambil
# pada posisi mendatar dengan arah yang paling merugikan.

V_EKSTREM = 11.0
CT_MAKS = 1.133
LAMBDA_EKSTREM = 8.0
OMEGA_EKSTREM = LAMBDA_EKSTREM * V_EKSTREM / JARI_ROTOR
CP_BETZ = 16.0 / 27.0
GRAVITASI = 9.81
SIGMA_U_KAYU = 89.0e6
E_KAYU = 13.5e9
FAKTOR_KEAMANAN = 2.0

# Uji lendutan bilah SB-7 baru yang terbukti tahan pada 11 m/s di turbin yang sama
# (Hosman 2012, subbab 7.3 dan 9.2): beban 1,2 kg di ujung bilah sepanjang bebas 750 mm
# melendutkan ujungnya 40 mm.
MASSA_UJI_LENDUT = 1.2
LENDUT_SB7 = 0.040

DORONG_EKSTREM = 0.5 * RHO * V_EKSTREM**2 * LUAS * CT_MAKS
DORONG_PER_BILAH = DORONG_EKSTREM / JUMLAH_BILAH
TORSI_BETZ = CP_BETZ * 0.5 * RHO * LUAS * V_EKSTREM**3 / OMEGA_EKSTREM
TORSI_BETZ_PER_BILAH = TORSI_BETZ / JUMLAH_BILAH

# Beban per satuan panjang q = k_q r pada r0..R, dinormalkan ke gaya dorong dan torsi per bilah.
K_DORONG = DORONG_PER_BILAH / ((JARI_ROTOR**2 - JARI_PANGKAL_PROFIL**2) / 2.0)
K_TANGENSIAL = TORSI_BETZ_PER_BILAH / ((JARI_ROTOR**3 - JARI_PANGKAL_PROFIL**3) / 3.0)


def sifat_poligon(titik):
    """Luas, titik berat, dan momen kedua luas poligon tertutup (teorema Green).

    Mengembalikan luas, titik berat (x̄, ȳ), serta integral ∫x² dA, ∫y² dA, dan ∫xy dA
    terhadap titik berat.
    """
    x = titik[:, 0]
    y = titik[:, 1]
    x_berikut = np.roll(x, -1)
    y_berikut = np.roll(y, -1)
    silang = x * y_berikut - x_berikut * y

    luas = 0.5 * np.sum(silang)
    pusat_x = np.sum((x + x_berikut) * silang) / (6.0 * luas)
    pusat_y = np.sum((y + y_berikut) * silang) / (6.0 * luas)
    integral_xx = np.sum((x**2 + x * x_berikut + x_berikut**2) * silang) / 12.0
    integral_yy = np.sum((y**2 + y * y_berikut + y_berikut**2) * silang) / 12.0
    suku_xy = x * y_berikut + 2.0 * x * y + 2.0 * x_berikut * y_berikut + x_berikut * y
    integral_xy = np.sum(suku_xy * silang) / 24.0

    # Arah keliling dapat searah jarum jam; tanda disamakan agar luas positif.
    tanda = 1.0 if luas > 0.0 else -1.0
    luas = tanda * luas
    integral_xx = tanda * integral_xx - luas * pusat_x**2
    integral_yy = tanda * integral_yy - luas * pusat_y**2
    integral_xy = tanda * integral_xy - luas * pusat_x * pusat_y
    return luas, pusat_x, pusat_y, integral_xx, integral_yy, integral_xy


def penampang_struktur(stasiun):
    """Sifat penampang NACA 44xx bertebal terukur dalam sumbu aksial a dan tangensial b.

    a searah sumbu rotor ke arah datangnya angin, b searah gerak bilah. Profil diputar sebesar
    sudut tali busur terhadap bidang rotor, sama seperti pada gambar teknik.
    I_aa = ∫a² dA, I_bb = ∫b² dA, dan I_ab = ∫ab dA terhadap titik berat penampang, sesuai
    dengan rumus lentur takseimbang di tegangan_bilah.
    """
    profil = profil_naca44(stasiun["tc"], 200)
    tali_busur = stasiun["c"]
    sudut = math.radians(stasiun["sudut"])
    jarak_tali = (profil[:, 0] - POSISI_SUMBU_PUNTIR) * tali_busur
    jarak_tebal = profil[:, 1] * tali_busur
    aksial = -jarak_tali * math.sin(sudut) - jarak_tebal * math.cos(sudut)
    tangensial = -jarak_tali * math.cos(sudut) + jarak_tebal * math.sin(sudut)

    luas, pusat_a, pusat_b, iaa, ibb, iab = sifat_poligon(np.column_stack([aksial, tangensial]))
    matriks = np.array([[iaa, iab], [iab, ibb]])
    i_minimum = float(np.linalg.eigvalsh(matriks)[0])
    return {
        "A": luas,
        "Iaa": iaa,
        "Ibb": ibb,
        "Iab": iab,
        "Imin": i_minimum,
        "a": aksial - pusat_a,
        "b": tangensial - pusat_b,
    }


PENAMPANG = [penampang_struktur(stasiun) for stasiun in STASIUN]


def momen_beban_luar(jari, koefisien):
    """∫ dari jari sampai R dari (r - jari) k r dr, momen beban q = k r di luar jari."""
    return koefisien * (
        (JARI_ROTOR**3 - jari**3) / 3.0
        - jari * (JARI_ROTOR**2 - jari**2) / 2.0
    )


def tegangan_bilah(rasio_massa_jenis):
    """Tegangan normal terbesar pada tepi dalam setiap elemen bilah saat beban ekstrem.

    σ = N/A + c_1 a + c_2 b, dengan c_1 dan c_2 memenuhi kesetimbangan momen penampang
    ∫σ a dA = c_1 I_aa + c_2 I_ab = -M_a dan ∫σ b dA = c_1 I_ab + c_2 I_bb = -M_b.
    """
    massa_jenis = rasio_massa_jenis * RHO_KAYU
    hasil = []

    for indeks, (stasiun, penampang) in enumerate(zip(STASIUN, PENAMPANG)):
        jari_tepi = stasiun["r"] - LEBAR_ELEMEN / 2.0

        # Gaya dorong ke hilir (-a) dan gaya tangensial searah gerak bilah (+b).
        momen_a = -momen_beban_luar(jari_tepi, K_DORONG)
        momen_b_aero = momen_beban_luar(jari_tepi, K_TANGENSIAL)

        gaya_sentrifugal = 0.0
        momen_berat = 0.0
        for stasiun_luar, penampang_luar in zip(STASIUN[indeks:], PENAMPANG[indeks:]):
            massa_elemen = massa_jenis * penampang_luar["A"] * LEBAR_ELEMEN
            gaya_sentrifugal += massa_elemen * OMEGA_EKSTREM**2 * stasiun_luar["r"]
            momen_berat += massa_elemen * GRAVITASI * (stasiun_luar["r"] - jari_tepi)

        determinan = penampang["Iaa"] * penampang["Ibb"] - penampang["Iab"] ** 2
        tegangan_maks = 0.0
        for arah_berat in (1.0, -1.0):
            momen_b = momen_b_aero + arah_berat * momen_berat
            koef_a = (-momen_a * penampang["Ibb"] + momen_b * penampang["Iab"]) / determinan
            koef_b = (-momen_b * penampang["Iaa"] + momen_a * penampang["Iab"]) / determinan
            tegangan = (
                gaya_sentrifugal / penampang["A"]
                + koef_a * penampang["a"]
                + koef_b * penampang["b"]
            )
            tegangan_maks = max(tegangan_maks, float(np.max(np.abs(tegangan))))

        hasil.append({
            "r_tepi": jari_tepi,
            "momen_dorong": -momen_a,
            "momen_tangensial": momen_b_aero,
            "momen_berat": momen_berat,
            "tegangan_sentrifugal": gaya_sentrifugal / penampang["A"],
            "tegangan_maks": tegangan_maks,
        })
    return hasil


def faktor_keamanan(rasio_massa_jenis):
    """σ_u/σ_maks dengan σ_u = k · 89 MPa."""
    tegangan = max(baris["tegangan_maks"] for baris in tegangan_bilah(rasio_massa_jenis))
    return rasio_massa_jenis * SIGMA_U_KAYU / tegangan


def balok_bilah(rasio_massa_jenis, sub_elemen=10):
    """Elemen hingga balok Euler-Bernoulli (Hermite kubik) bilah terjepit di r = 0,225 m.

    Kekakuan lentur memakai momen kedua luas minimum (sumbu utama) setiap stasiun, dan sifat
    penampang dibuat tetap sepanjang lebar elemen 75 mm seperti pada perhitungan J. Mengembalikan
    lendutan ujung akibat gaya dorong ekstrem, lendutan ujung akibat beban uji 1,2 kg di ujung,
    dan frekuensi pribadi lentur pertama tanpa putaran.
    """
    massa_jenis = rasio_massa_jenis * RHO_KAYU
    modulus = rasio_massa_jenis * E_KAYU
    jumlah_elemen = len(STASIUN) * sub_elemen
    panjang = LEBAR_ELEMEN / sub_elemen
    derajat_bebas = 2 * (jumlah_elemen + 1)
    kekakuan = np.zeros((derajat_bebas, derajat_bebas))
    massa = np.zeros((derajat_bebas, derajat_bebas))
    gaya_dorong = np.zeros(derajat_bebas)

    for elemen in range(jumlah_elemen):
        penampang = PENAMPANG[elemen // sub_elemen]
        jari_dalam = JARI_PANGKAL_PROFIL + elemen * panjang
        jari_luar = jari_dalam + panjang
        ei = modulus * penampang["Imin"]
        mu = massa_jenis * penampang["A"]
        L = panjang

        kekakuan_elemen = ei / L**3 * np.array([
            [12.0, 6.0 * L, -12.0, 6.0 * L],
            [6.0 * L, 4.0 * L**2, -6.0 * L, 2.0 * L**2],
            [-12.0, -6.0 * L, 12.0, -6.0 * L],
            [6.0 * L, 2.0 * L**2, -6.0 * L, 4.0 * L**2],
        ])
        massa_elemen = mu * L / 420.0 * np.array([
            [156.0, 22.0 * L, 54.0, -13.0 * L],
            [22.0 * L, 4.0 * L**2, 13.0 * L, -3.0 * L**2],
            [54.0, 13.0 * L, 156.0, -22.0 * L],
            [-13.0 * L, -3.0 * L**2, -22.0 * L, 4.0 * L**2],
        ])
        # Beban terbagi linear q1 → q2 diubah menjadi gaya simpul setara.
        beban_dalam = K_DORONG * jari_dalam
        beban_luar = K_DORONG * jari_luar
        gaya_elemen = L / 60.0 * np.array([
            21.0 * beban_dalam + 9.0 * beban_luar,
            L * (3.0 * beban_dalam + 2.0 * beban_luar),
            9.0 * beban_dalam + 21.0 * beban_luar,
            -L * (2.0 * beban_dalam + 3.0 * beban_luar),
        ])

        indeks = [2 * elemen, 2 * elemen + 1, 2 * elemen + 2, 2 * elemen + 3]
        for baris in range(4):
            gaya_dorong[indeks[baris]] += gaya_elemen[baris]
            for kolom in range(4):
                kekakuan[indeks[baris], indeks[kolom]] += kekakuan_elemen[baris, kolom]
                massa[indeks[baris], indeks[kolom]] += massa_elemen[baris, kolom]

    # Pangkal terjepit: lendutan dan sudut simpul pertama nol.
    bebas = np.arange(2, derajat_bebas)
    kekakuan_bebas = kekakuan[np.ix_(bebas, bebas)]
    massa_bebas = massa[np.ix_(bebas, bebas)]

    lendutan_dorong = np.linalg.solve(kekakuan_bebas, gaya_dorong[bebas])[-2]
    gaya_uji = np.zeros(len(bebas))
    gaya_uji[-2] = MASSA_UJI_LENDUT * GRAVITASI
    lendutan_uji = np.linalg.solve(kekakuan_bebas, gaya_uji)[-2]
    nilai_eigen = linalg.eigh(kekakuan_bebas, massa_bebas, eigvals_only=True)
    frekuensi = math.sqrt(nilai_eigen[0]) / (2.0 * math.pi)
    return {
        "lendutan_dorong": lendutan_dorong,
        "lendutan_uji": lendutan_uji,
        "frekuensi": frekuensi,
    }


def ringkasan_struktur(rasio_massa_jenis):
    tegangan = tegangan_bilah(rasio_massa_jenis)
    terbesar = max(tegangan, key=lambda baris: baris["tegangan_maks"])
    balok = balok_bilah(rasio_massa_jenis)
    return {
        "k": rasio_massa_jenis,
        "rho": rasio_massa_jenis * RHO_KAYU,
        "sigma_u": rasio_massa_jenis * SIGMA_U_KAYU,
        "E": rasio_massa_jenis * E_KAYU,
        "tegangan_maks": terbesar["tegangan_maks"],
        "r_kritis": terbesar["r_tepi"],
        "sf": rasio_massa_jenis * SIGMA_U_KAYU / terbesar["tegangan_maks"],
        "lendutan_dorong": balok["lendutan_dorong"],
        "lendutan_uji": balok["lendutan_uji"],
        "frekuensi": balok["frekuensi"],
    }


# J bilah terkecil: k terkecil yang masih memberi faktor keamanan 2.
RASIO_MINIMUM = optimize.brentq(
    lambda k: faktor_keamanan(k) - FAKTOR_KEAMANAN,
    0.05,
    1.0,
    xtol=1e-10,
)
STRUKTUR_ACUAN = ringkasan_struktur(1.0)
STRUKTUR_OPTIMASI = ringkasan_struktur(RASIO_MINIMUM)
TEGANGAN_ACUAN = tegangan_bilah(1.0)
FREKUENSI_3P = 3.0 * OMEGA_EKSTREM / (2.0 * math.pi)

# Modulus elastisitas paling kecil yang masih memenuhi dua syarat kekakuan pada k minimum:
# f_1 ∝ √E tidak di bawah 3P, dan lendutan uji ∝ 1/E tidak melebihi 40 mm (bilah SB-7).
E_SYARAT_FREKUENSI = STRUKTUR_OPTIMASI["E"] * (FREKUENSI_3P / STRUKTUR_OPTIMASI["frekuensi"]) ** 2
E_SYARAT_LENDUTAN = STRUKTUR_OPTIMASI["E"] * STRUKTUR_OPTIMASI["lendutan_uji"] / LENDUT_SB7
E_SYARAT = max(E_SYARAT_FREKUENSI, E_SYARAT_LENDUTAN)

J_ACUAN = J_BILAH_KAYU
J_OPTIMASI = RASIO_MINIMUM * J_BILAH_KAYU
