"""Parameter turbin dan data sumber untuk simulasi inersia rotor.

Rotor kayu tiga bilah Ø1,8 m rancangan Hugh Piggott yang diuji Hosman (2012): geometri bilah
terukur, data rotor, generator, dan gesekan, sifat kayu, serta konstanta umum. Semua besaran
dalam satuan SI, kecuali nama yang berakhiran _MM (milimeter).
"""

import math


# Hasil ukur bilah rotor HP Ø1,8 m (Hosman 2012, Tabel C.1), dari pangkal ke ujung (mm).
# Kolom: jari-jari r, tali busur c, sudut bilah terukur dari sisi tekan datar (°),
# tebal relatif profil pendekatan (NACA 4415 = 0,15; NACA 4412 = 0,12), dan
# sudut tali busur profil pendekatan terhadap bidang rotor (°).
STASIUN_BILAH = (
    (262.5, 110.0, 16.0, 0.15, 13.5),
    (337.5, 106.0, 12.7, 0.15, 10.2),
    (412.5, 99.0, 9.6, 0.15, 7.1),
    (487.5, 91.0, 7.2, 0.15, 4.7),
    (562.5, 84.0, 5.5, 0.15, 3.0),
    (637.5, 76.0, 4.1, 0.15, 2.3),
    (712.5, 69.0, 3.0, 0.15, 1.2),
    (787.5, 61.0, 2.3, 0.12, 0.5),
    (862.5, 54.0, 2.0, 0.12, 0.2),
)
LEBAR_ELEMEN_MM = 75.0
JARI_ROTOR_MM = 900.0
JARI_AWAL_AERODINAMIK_MM = STASIUN_BILAH[0][0] - LEBAR_ELEMEN_MM / 2.0
POSISI_SUMBU_PUNTIR = 0.25

# Rotor kayu tiga bilah Ø1,8 m rancangan Piggott yang diuji Hosman (2012).
# C_p dan λ adalah puncak kurva C_p-λ terukur pada angin 4,14 m/s (rotor HP-round,
# Hosman 2012, Tabel 9.1). Kecepatan mulai berputar tanpa beban terukur 3,0 m/s.
RHO = 1.225
JUMLAH_BILAH = 3
JARI_ROTOR = JARI_ROTOR_MM / 1000.0
LUAS = math.pi * JARI_ROTOR**2
CP = 0.26
LAMBDA = 5.6
V_ANGIN = 4.14
V_MULAI_PUTAR = 3.0

# Generator fluks aksial magnet permanen dan penyearah (Hosman 2012): tegangan keluaran
# penyearah tanpa beban mencapai 12 V pada sekitar 250 rpm, dan hambatan stator setara 0,16 Ω.
# K_e = 12 V / (250 · 2π/60 rad/s) = 0,458 V·s/rad; K_t = K_e karena E_a I_a = τ_e ω.
KE = 0.458
KT = KE
RA = 0.16

# Putaran pada λ terukur. Gesekan bantalan dibuat viskos dengan c_r = 0,05 N·m / ω_λ, yaitu
# torsi gesek statis terukur (Hosman 2012, Lampiran C) yang dibagi putaran kerja.
OMEGA_LAMBDA = LAMBDA * V_ANGIN / JARI_ROTOR
TORSI_GESEK_STATIS = 0.05
CR = 0.0019
CR_PEMBANDING = 0.0005

# Massa jenis kayu Douglas-fir pesisir (Oregon pine) pada kadar air 12%: berat jenis 0,48
# (Wood Handbook), sehingga ρ ≈ 0,48 × 1,12 × 1000 ≈ 540 kg/m³.
RHO_KAYU = 540.0

# Tebal relatif rata-rata tiga bilah yang diuji (Hosman 2012, Gambar 2.4, garis "actual,
# average"), dibaca langsung dari data vektor grafik pada r = 150, 300, ..., 900 mm. Bilah
# yang diuji lebih tebal daripada profil rancangannya (12-22%).
JARI_TEBAL_UKUR = (150.0, 300.0, 450.0, 600.0, 750.0, 900.0)
TEBAL_RELATIF_UKUR = (0.2953, 0.2126, 0.1715, 0.1550, 0.1378, 0.1340)

# Massa satu bilah utuh (bagian berprofil dan blok pangkal) disebut sekitar 1 kg oleh
# Hosman (2012, Lampiran C).
MASSA_BILAH_UTUH = 1.0

# Pembanding efisiensi listrik terukur Hosman (2012, Tabel 5.1) pada 5,2 m/s dengan
# beban yang menahan tegangan sekitar 12 V.
DAYA_DUMP_HOSMAN = 42.2
DAYA_AERO_HOSMAN = 61.4

FAKTOR_TS = -math.log(0.02)
RAD_KE_RPM = 60.0 / (2.0 * math.pi)
LEBAR_ELEMEN = LEBAR_ELEMEN_MM / 1000.0
JARI_PANGKAL_PROFIL = JARI_AWAL_AERODINAMIK_MM / 1000.0
