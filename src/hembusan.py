"""Respons poros terhadap hembusan angin (model taklinear dengan kurva C_p-λ terukur)."""

import math

import numpy as np
from scipy import integrate
from scipy import optimize

from parameter import (
    CR,
    JARI_ROTOR,
    KE,
    LUAS,
    RA,
    RHO,
    V_ANGIN,
)
from konversi_tunak import RB, REDAMAN


# J dω/dt = τ_a − (c_r + c_e0) ω, dengan τ_a = ½ρAR v² C_p(λ)/λ + c_r ω dan λ = ωR/v.
# C_p(λ) adalah kurva yang digambar Hosman (2012, Gambar 8.2b) melalui data terukur rotor ini
# pada angin 4,13 m/s, dibaca langsung dari data vektor grafiknya, lalu didekati dengan
# polinomial derajat tiga. Kurva itu hanya mencakup λ = 5,10-8,40, sehingga simulasi
# diperiksa agar λ tidak keluar dari rentang tersebut.

LAMBDA_KURVA = np.array([
    5.0995, 5.1997, 5.2990, 5.3992, 5.4995, 5.5997, 5.7000, 5.7992, 5.8995, 5.9997,
    6.0990, 6.1992, 6.2995, 6.3997, 6.5000, 6.5992, 6.6995, 6.7997, 6.9000, 6.9992,
    7.0995, 7.1997, 7.3000, 7.3992, 7.4995, 7.5997, 7.6990, 7.7992, 7.8995, 7.9997,
    8.1000, 8.1992, 8.2995, 8.3997,
])
CP_KURVA = np.array([
    0.25308, 0.25646, 0.25892, 0.26048, 0.26126, 0.26113, 0.26022, 0.25841, 0.25594, 0.25269,
    0.24880, 0.24413, 0.23894, 0.23310, 0.22661, 0.21960, 0.21207, 0.20402, 0.19546, 0.18650,
    0.17703, 0.16730, 0.15704, 0.14653, 0.13576, 0.12472, 0.11330, 0.10175, 0.09007, 0.07813,
    0.06606, 0.05386, 0.04166, 0.02933,
])
KOEFISIEN_CP = np.polyfit(LAMBDA_KURVA, CP_KURVA, 3)
GALAT_CP_MAKS = float(np.max(np.abs(np.polyval(KOEFISIEN_CP, LAMBDA_KURVA) - CP_KURVA)))
LAMBDA_KURVA_MIN = float(LAMBDA_KURVA[0])
LAMBDA_KURVA_MAKS = float(LAMBDA_KURVA[-1])


def koefisien_daya(rasio):
    return np.polyval(KOEFISIEN_CP, rasio)


def torsi_terukur(kecepatan, omega):
    """Torsi yang terbaca rem prony: torsi aerodinamik setelah dikurangi gesekan bantalan."""
    rasio = omega * JARI_ROTOR / kecepatan
    return 0.5 * RHO * LUAS * JARI_ROTOR * kecepatan**2 * koefisien_daya(rasio) / rasio


def torsi_aero(kecepatan, omega):
    """Torsi aerodinamik bilah: τ_a = τ_ukur + c_r ω."""
    return torsi_terukur(kecepatan, omega) + CR * omega


def omega_seimbang(kecepatan, redaman=REDAMAN):
    """Putaran tunak model taklinear: τ_a(v, ω) = Bω, dicari pada sisi kanan puncak C_p."""
    return optimize.brentq(
        lambda omega: torsi_aero(kecepatan, omega) - redaman * omega,
        LAMBDA_KURVA_MIN * kecepatan / JARI_ROTOR,
        LAMBDA_KURVA_MAKS * kecepatan / JARI_ROTOR,
    )


def redaman_aero(kecepatan, omega):
    """c_a = −∂τ_a/∂ω pada v tetap (turunan numerik beda tengah)."""
    langkah = 1e-4 * omega
    torsi_naik = torsi_aero(kecepatan, omega + langkah)
    torsi_turun = torsi_aero(kecepatan, omega - langkah)
    return -(torsi_naik - torsi_turun) / (2.0 * langkah)


OMEGA_SEIMBANG = omega_seimbang(V_ANGIN)
LAMBDA_SEIMBANG = OMEGA_SEIMBANG * JARI_ROTOR / V_ANGIN
CA_SEIMBANG = redaman_aero(V_ANGIN, OMEGA_SEIMBANG)

# Hembusan "1 − cos": angin naik dari 4,14 m/s ke 4,64 m/s lalu kembali dalam 6 s.
HEMBUSAN_AWAL = 2.0
HEMBUSAN_LAMA = 6.0
HEMBUSAN_TAMBAH = 0.5
WAKTU_HEMBUSAN = np.linspace(0.0, 20.0, 4001)


def angin_hembusan(waktu):
    fase = (waktu - HEMBUSAN_AWAL) / HEMBUSAN_LAMA
    if 0.0 <= fase <= 1.0:
        return V_ANGIN + 0.5 * HEMBUSAN_TAMBAH * (1.0 - math.cos(2.0 * math.pi * fase))
    return V_ANGIN


def daya_beban(omega):
    arus = KE * omega / (RA + RB)
    return arus**2 * RB


def simulasi_hembusan(momen_inersia):
    def turunan(waktu, keadaan):
        omega = keadaan[0]
        kecepatan = angin_hembusan(waktu)
        return [(torsi_aero(kecepatan, omega) - REDAMAN * omega) / momen_inersia]

    solusi = integrate.solve_ivp(
        turunan,
        (WAKTU_HEMBUSAN[0], WAKTU_HEMBUSAN[-1]),
        [OMEGA_SEIMBANG],
        t_eval=WAKTU_HEMBUSAN,
        rtol=1e-9,
        atol=1e-9,
        max_step=0.01,
    )
    omega = solusi.y[0]
    kecepatan = np.array([angin_hembusan(waktu) for waktu in WAKTU_HEMBUSAN])
    rasio = omega * JARI_ROTOR / kecepatan
    daya = daya_beban(omega)
    return {
        "J": momen_inersia,
        "omega": omega,
        "v": kecepatan,
        "lambda": rasio,
        "cp": koefisien_daya(rasio),
        "daya": daya,
        "energi": integrate.trapezoid(daya, WAKTU_HEMBUSAN),
        "tau_linear": momen_inersia / (REDAMAN + CA_SEIMBANG),
    }


def simulasi_kuasi_tunak():
    """Batas J → 0: poros selalu berada pada putaran seimbang untuk angin sesaat."""
    kecepatan = np.array([angin_hembusan(waktu) for waktu in WAKTU_HEMBUSAN])
    omega = np.array([omega_seimbang(nilai) for nilai in kecepatan])
    daya = daya_beban(omega)
    return {
        "omega": omega,
        "v": kecepatan,
        "lambda": omega * JARI_ROTOR / kecepatan,
        "daya": daya,
        "energi": integrate.trapezoid(daya, WAKTU_HEMBUSAN),
    }


def ringkas_hembusan(hasil, kuasi):
    indeks_puncak = int(np.argmax(hasil["daya"]))
    indeks_puncak_kuasi = int(np.argmax(kuasi["daya"]))
    return {
        "lambda_min": float(np.min(hasil["lambda"])),
        "lambda_maks": float(np.max(hasil["lambda"])),
        "daya_puncak": float(hasil["daya"][indeks_puncak]),
        "tunda_puncak": float(WAKTU_HEMBUSAN[indeks_puncak] - WAKTU_HEMBUSAN[indeks_puncak_kuasi]),
        "selisih_daya_maks": float(np.max(np.abs(hasil["daya"] - kuasi["daya"]))),
        "energi": hasil["energi"],
    }
