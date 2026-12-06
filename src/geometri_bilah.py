"""Geometri bilah dan momen inersia bilah.

Profil NACA 44xx, tebal relatif terukur pada setiap stasiun, dan momen inersia tiga bilah
J_bilah = N_b Σ ρ A_i r_i² Δr dari geometri terukur.
"""

import math

import numpy as np

from parameter import (
    JARI_PANGKAL_PROFIL,
    JARI_TEBAL_UKUR,
    JUMLAH_BILAH,
    LEBAR_ELEMEN,
    MASSA_BILAH_UTUH,
    RHO_KAYU,
    STASIUN_BILAH,
    TEBAL_RELATIF_UKUR,
)


def profil_naca44(tebal, jumlah_titik=40):
    """Keliling profil NACA 44xx (lengkung 4% pada 40% tali busur) dalam satuan tali busur.

    tebal: tebal relatif, misalnya 0,12 untuk NACA 4412 dan 0,15 untuk NACA 4415.
    Urutan titik: tepi belakang -> sisi atas -> tepi depan -> sisi bawah.
    Kolom 0 adalah jarak sepanjang tali busur, kolom 1 adalah tebal ke sisi atas.
    """
    lengkung_maks = 0.04
    posisi_lengkung = 0.4
    atas = []
    bawah = []

    for indeks in range(jumlah_titik + 1):
        beta = math.pi * indeks / jumlah_titik
        x = 0.5 * (1.0 - math.cos(beta))

        setengah_tebal = 5.0 * tebal * (
            0.2969 * math.sqrt(x)
            - 0.1260 * x
            - 0.3516 * x**2
            + 0.2843 * x**3
            - 0.1036 * x**4
        )

        if x < posisi_lengkung:
            garis_tengah = lengkung_maks / posisi_lengkung**2 * (2.0 * posisi_lengkung * x - x**2)
        else:
            garis_tengah = lengkung_maks / (1.0 - posisi_lengkung) ** 2 * (
                1.0 - 2.0 * posisi_lengkung + 2.0 * posisi_lengkung * x - x**2
            )

        atas.append((x, garis_tengah + setengah_tebal))
        bawah.append((x, garis_tengah - setengah_tebal))

    keliling = list(reversed(atas)) + bawah[1:-1]
    return np.array(keliling)


def koefisien_luas_naca():
    """Luas profil NACA 4 digit dibagi (tebal relatif × tali busur²), dari rumus tebalnya."""
    integral = (
        0.2969 * 2.0 / 3.0
        - 0.1260 / 2.0
        - 0.3516 / 3.0
        + 0.2843 / 4.0
        - 0.1036 / 5.0
    )
    return 10.0 * integral

def tebal_relatif_terukur(jari_mm):
    """Tebal relatif terukur pada jari-jari tertentu (interpolasi linear antartitik ukur)."""
    return float(np.interp(jari_mm, JARI_TEBAL_UKUR, TEBAL_RELATIF_UKUR))


def data_stasiun():
    """Jari-jari (m), tali busur (m), sudut tali busur (°), dan tebal relatif terukur."""
    daftar = []
    for jari_mm, tali_busur_mm, _, _, sudut in STASIUN_BILAH:
        daftar.append({
            "r": jari_mm / 1000.0,
            "c": tali_busur_mm / 1000.0,
            "sudut": sudut,
            "tc": tebal_relatif_terukur(jari_mm),
        })
    return daftar


STASIUN = data_stasiun()
KOEFISIEN_LUAS = koefisien_luas_naca()


def momen_inersia_bilah(massa_jenis):
    """J tiga bilah dan massa satu bilah dari sembilan stasiun hasil ukur Hosman (2012).

    J_bilah = N_b Σ ρ A_i r_i² Δr dengan A_i = k (t/c)_i c_i². Hanya bagian berprofil
    (r = 0,225-0,9 m) yang dihitung; ukuran blok pangkal tidak dilaporkan oleh sumber.
    """
    momen_satu_bilah = 0.0
    massa_satu_bilah = 0.0

    for stasiun in STASIUN:
        luas_penampang = KOEFISIEN_LUAS * stasiun["tc"] * stasiun["c"] ** 2
        massa_elemen = massa_jenis * luas_penampang * LEBAR_ELEMEN
        massa_satu_bilah += massa_elemen
        momen_satu_bilah += massa_elemen * stasiun["r"] ** 2

    return JUMLAH_BILAH * momen_satu_bilah, massa_satu_bilah


J_BILAH_KAYU, MASSA_BILAH_KAYU = momen_inersia_bilah(RHO_KAYU)

# Batas atas J blok pangkal dari massa bilah utuh: sisa massa (1 kg - bagian berprofil) berada
# di dalam r = 0,225 m, sehingga J-nya tidak lebih dari N_b m_pangkal (0,225 m)².
MASSA_PANGKAL = MASSA_BILAH_UTUH - MASSA_BILAH_KAYU
J_PANGKAL_MAKS = JUMLAH_BILAH * MASSA_PANGKAL * JARI_PANGKAL_PROFIL**2
