"""Fungsi alih poros, respons langkah, dan kepekaan terhadap J_0.

G_m(s) = K_m/(τ_m s + 1) dan fungsi alih total G(s) dari torsi ke tegangan beban, dengan τ_m dan
t_s,2% dibaca dari kurva respons langkah.
"""

import math

import numpy as np
from scipy import signal

from parameter import (
    CR,
    CR_PEMBANDING,
    FAKTOR_TS,
    RAD_KE_RPM,
)
from geometri_bilah import MASSA_BILAH_KAYU
from konversi_tunak import (
    CE0,
    FAKTOR_V_PER_OMEGA,
    TORSI,
)
from struktur_bilah import J_ACUAN, J_OPTIMASI


# ---------------------------------------------------------------------------
# Ringkasan rotor untuk satu nilai J
# ---------------------------------------------------------------------------

def ringkasan_rotor(momen_inersia, gesekan=CR):
    redaman = gesekan + CE0
    penguatan = 1.0 / redaman
    tau = momen_inersia / redaman
    omega_akhir = penguatan * TORSI
    return {
        "J": momen_inersia,
        "cr": gesekan,
        # Bentuk luar sama, sehingga massa bagian berprofil tiap bilah sebanding dengan J.
        "massa_bilah_g": momen_inersia / J_ACUAN * MASSA_BILAH_KAYU * 1000.0,
        "Km": penguatan,
        "tau": tau,
        "ts": FAKTOR_TS * tau,
        "omega": omega_akhir,
        "rpm": omega_akhir * RAD_KE_RPM,
        "energi": 0.5 * momen_inersia * omega_akhir**2,
    }


ACUAN = ringkasan_rotor(J_ACUAN)
OPTIMASI = ringkasan_rotor(J_OPTIMASI)
PEMBANDING = ringkasan_rotor(J_ACUAN, CR_PEMBANDING)

SELISIH_TS = ACUAN["ts"] - OPTIMASI["ts"]
PERSEN_TS = SELISIH_TS / ACUAN["ts"] * 100.0


# ---------------------------------------------------------------------------
# Fungsi alih poros dan respons langkah
# ---------------------------------------------------------------------------
#
# Transformasi Laplace neraca torsi J dω/dt = τ_a − (c_r + c_e0)ω dengan ω(0) = 0:
#     G_m(s) = Ω(s)/T_a(s) = K_m / (τ_m s + 1),
#     K_m = 1/(c_r + c_e0),  τ_m = J/(c_r + c_e0).
# Generator dan beban tidak menyimpan energi, sehingga fungsi alih total dari torsi
# ke tegangan beban hanya dikalikan K_e R_b/(R_a + R_b):
#     G(s) = V(s)/T_a(s) = K_m K_e [R_b/(R_a + R_b)] / (τ_m s + 1).

WAKTU_SIMULASI = np.linspace(0.0, 25.0, 25001)
PITA_PENETAPAN = 0.02


def fungsi_alih_poros(ringkasan):
    """G_m(s) = K_m / (τ_m s + 1), dari torsi aerodinamik ke putaran poros."""
    return signal.TransferFunction([ringkasan["Km"]], [ringkasan["tau"], 1.0])


def fungsi_alih_total(ringkasan):
    """G(s) = K_m K_e R_b/(R_a + R_b) / (τ_m s + 1), dari torsi aerodinamik ke tegangan beban."""
    penguatan_total = ringkasan["Km"] * FAKTOR_V_PER_OMEGA
    return signal.TransferFunction([penguatan_total], [ringkasan["tau"], 1.0])


def penguatan_tunak(fungsi_alih):
    """Nilai fungsi alih pada s = 0."""
    return fungsi_alih.num[-1] / fungsi_alih.den[-1]


def respons_langkah(fungsi_alih, besar_langkah, waktu=WAKTU_SIMULASI):
    """Keluaran fungsi alih jika masukannya naik secara langkah dari nol ke besar_langkah."""
    _, keluaran_satuan = signal.step(fungsi_alih, T=waktu)
    return besar_langkah * keluaran_satuan


def waktu_mencapai(waktu, respons, nilai_target):
    """Waktu pertama kali respons yang naik monoton mencapai nilai_target (interpolasi linear)."""
    indeks = int(np.argmax(respons >= nilai_target))
    waktu_kiri = waktu[indeks - 1]
    waktu_kanan = waktu[indeks]
    respons_kiri = respons[indeks - 1]
    respons_kanan = respons[indeks]
    pecahan = (nilai_target - respons_kiri) / (respons_kanan - respons_kiri)
    return waktu_kiri + pecahan * (waktu_kanan - waktu_kiri)


def uji_fungsi_alih(ringkasan):
    """Respons langkah G_m(s) dan G(s) terhadap torsi τ_a, beserta τ_m dan t_s,2% dari kurva."""
    poros = fungsi_alih_poros(ringkasan)
    total = fungsi_alih_total(ringkasan)
    omega = respons_langkah(poros, TORSI)
    tegangan = respons_langkah(total, TORSI)
    omega_akhir = ringkasan["omega"]

    # Pembanding: solusi waktu dari transformasi Laplace balik, ω_∞(1 − e^(−t/τ_m)).
    omega_rumus = omega_akhir * (1.0 - np.exp(-WAKTU_SIMULASI / ringkasan["tau"]))
    selisih_relatif = np.max(np.abs(omega - omega_rumus)) / omega_akhir

    target_tau = (1.0 - math.exp(-1.0)) * omega_akhir
    target_ts = (1.0 - PITA_PENETAPAN) * omega_akhir

    return {
        "omega": omega,
        "tegangan": tegangan,
        "penguatan_poros": penguatan_tunak(poros),
        "penguatan_total": penguatan_tunak(total),
        "tau_kurva": waktu_mencapai(WAKTU_SIMULASI, omega, target_tau),
        "ts_kurva": waktu_mencapai(WAKTU_SIMULASI, omega, target_ts),
        "selisih_relatif": selisih_relatif,
    }


def hitung_semua_respons():
    return {
        "acuan": uji_fungsi_alih(ACUAN),
        "teroptimasi": uji_fungsi_alih(OPTIMASI),
        "pembanding": uji_fungsi_alih(PEMBANDING),
    }


# ---------------------------------------------------------------------------
# Kepekaan terhadap J_0 (hub, kedua piringan generator, dan blok pangkal bilah)
# ---------------------------------------------------------------------------
#
# J = J_bilah + J_0, dan J_0 tidak berubah ketika bilah diganti. Selisih τ_m = ΔJ/B tidak
# bergantung pada J_0, tetapi persentase penurunannya menjadi ΔJ/(J_acuan + J_0).

J0_CONTOH = (0.0, 0.1, 0.2)


def kepekaan_j0(j0):
    acuan = ringkasan_rotor(J_ACUAN + j0)
    optimasi = ringkasan_rotor(J_OPTIMASI + j0)
    return {
        "J0": j0,
        "ts_acuan": acuan["ts"],
        "ts_optimasi": optimasi["ts"],
        "persen": (acuan["ts"] - optimasi["ts"]) / acuan["ts"] * 100.0,
    }


KEPEKAAN = [kepekaan_j0(j0) for j0 in J0_CONTOH]
