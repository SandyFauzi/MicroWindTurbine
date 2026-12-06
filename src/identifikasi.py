"""Uji metode identifikasi J dari respons langkah beban pada data simulasi."""

import numpy as np
from scipy import integrate
from scipy import optimize

from parameter import (
    CR,
    JARI_ROTOR,
    KE,
    KT,
    RA,
    V_ANGIN,
)
from hembusan import (
    OMEGA_SEIMBANG,
    redaman_aero,
    torsi_aero,
)


# Pada angin tetap, hambatan beban dinaikkan secara langkah dari R_b = 4,68 Ω menjadi 5,3 Ω
# (arus turun, poros berputar lebih cepat). Untuk perubahan kecil di sekitar titik kerja baru,
# putaran mendekati nilai akhirnya secara eksponensial dengan τ = J/(c_r + c_e1 + c_a), sehingga
#     J_identifikasi = τ_ukur (c_r + c_e1 + c_a).
# Respons yang "terukur" di sini adalah hasil model taklinear yang dicuplik 50 Hz.

RB_UJI = 5.3
FREKUENSI_CUPLIK = 50.0
LAMA_UJI = 15.0


def uji_identifikasi(momen_inersia):
    ce1 = KT * KE / (RA + RB_UJI)
    redaman_baru = CR + ce1

    def turunan(_, keadaan):
        omega = keadaan[0]
        return [(torsi_aero(V_ANGIN, omega) - redaman_baru * omega) / momen_inersia]

    waktu = np.arange(0.0, LAMA_UJI + 1e-9, 1.0 / FREKUENSI_CUPLIK)
    solusi = integrate.solve_ivp(
        turunan,
        (0.0, LAMA_UJI),
        [OMEGA_SEIMBANG],
        t_eval=waktu,
        rtol=1e-10,
        atol=1e-10,
    )
    omega = solusi.y[0]

    def eksponensial(t, omega_akhir, tau):
        return omega_akhir - (omega_akhir - OMEGA_SEIMBANG) * np.exp(-t / tau)

    tebakan = [omega[-1], momen_inersia / redaman_baru]
    (omega_akhir, tau), _ = optimize.curve_fit(eksponensial, waktu, omega, p0=tebakan)
    ca_baru = redaman_aero(V_ANGIN, omega_akhir)
    j_identifikasi = tau * (redaman_baru + ca_baru)

    # Cara kedua: J dicari langsung dengan mencocokkan model taklinear pada data ω(t).
    def selisih_kuadrat(j_coba):
        coba = integrate.solve_ivp(
            lambda _, keadaan: [
                (torsi_aero(V_ANGIN, keadaan[0]) - redaman_baru * keadaan[0]) / j_coba
            ],
            (0.0, LAMA_UJI),
            [OMEGA_SEIMBANG],
            t_eval=waktu,
            rtol=1e-10,
            atol=1e-10,
        )
        return float(np.sum((coba.y[0] - omega) ** 2))

    cocok = optimize.minimize_scalar(
        selisih_kuadrat,
        bounds=(0.5 * j_identifikasi, 2.0 * j_identifikasi),
        method="bounded",
        options={"xatol": 1e-9},
    )
    return {
        "J": momen_inersia,
        "ce1": ce1,
        "omega_akhir": omega_akhir,
        "lambda_akhir": omega_akhir * JARI_ROTOR / V_ANGIN,
        "ca": ca_baru,
        "tau": tau,
        "J_identifikasi": j_identifikasi,
        "galat_persen": (j_identifikasi - momen_inersia) / momen_inersia * 100.0,
        "J_taklinear": cocok.x,
        "galat_taklinear_persen": (cocok.x - momen_inersia) / momen_inersia * 100.0,
    }
