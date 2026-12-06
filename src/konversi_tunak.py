"""Rantai konversi tunak dari kecepatan angin ke tegangan beban.

Torsi aerodinamik, beban resistor setara, redaman poros, serta faktor konversi setiap tahap
pada angin 4,14 m/s.
"""

from parameter import (
    CP,
    CR,
    DAYA_AERO_HOSMAN,
    DAYA_DUMP_HOSMAN,
    JARI_ROTOR,
    KE,
    KT,
    LAMBDA,
    LUAS,
    OMEGA_LAMBDA,
    RA,
    RAD_KE_RPM,
    RHO,
    V_ANGIN,
)


# C_p Hosman diukur dengan rem prony pada puli yang terpasang di hub, ketika kumparan
# generator terbuka (Hosman 2012, subbab 4.3.1 dan 8.2). Torsi yang terbaca rem prony
# (τ_rp) adalah torsi yang tersisa setelah gesekan bantalan hub, sehingga torsi aerodinamik
# bilah sama dengan torsi terukur ditambah torsi gesek: τ_a = τ_rp + c_r ω. Dengan cara ini
# gesekan tidak terhitung dua kali ketika neraca torsi poros dikurangi lagi dengan c_r ω.
FAKTOR_TORSI = RHO * LUAS * CP * JARI_ROTOR / (2.0 * LAMBDA)
DAYA_POROS_LAMBDA = CP * 0.5 * RHO * LUAS * V_ANGIN**3
TORSI_UKUR = FAKTOR_TORSI * V_ANGIN**2
TORSI = TORSI_UKUR + CR * OMEGA_LAMBDA

# Beban resistor setara R_b dipilih agar putaran tunak berada pada λ terukur:
#     τ_rp + c_r ω_λ = (c_r + c_e0) ω_λ  →  c_e0 = τ_rp/ω_λ
#     R_b = K_e K_t ω_λ/τ_rp − R_a
RB = round(KE * KT * OMEGA_LAMBDA / TORSI_UKUR - RA, 2)

CE0 = KT * KE / (RA + RB)
REDAMAN = CR + CE0
KM = 1.0 / REDAMAN

FAKTOR_PEMBAGI = RB / (RA + RB)
FAKTOR_V_PER_OMEGA = KE * FAKTOR_PEMBAGI
FAKTOR_TOTAL = KM * FAKTOR_V_PER_OMEGA

OMEGA_TUNAK = KM * TORSI
N_TUNAK = OMEGA_TUNAK * RAD_KE_RPM
GGL_TUNAK = KE * OMEGA_TUNAK
ARUS_TUNAK = GGL_TUNAK / (RA + RB)
TEGANGAN_TUNAK = ARUS_TUNAK * RB
DAYA_BEBAN = TEGANGAN_TUNAK * ARUS_TUNAK
DAYA_POROS_TUNAK = TORSI * OMEGA_TUNAK
DAYA_UKUR_TUNAK = TORSI_UKUR * OMEGA_TUNAK
DAYA_GESEK = CR * OMEGA_TUNAK**2
DAYA_RA = ARUS_TUNAK**2 * RA
LAMBDA_TUNAK = OMEGA_TUNAK * JARI_ROTOR / V_ANGIN

# Efisiensi listrik dibandingkan dengan Hosman (P_dump/P_aero), dan P_aero Hosman juga daya
# rem prony, sehingga pembaginya adalah daya terukur setelah gesekan bantalan.
EFISIENSI_LISTRIK = DAYA_BEBAN / DAYA_UKUR_TUNAK
EFISIENSI_HOSMAN = DAYA_DUMP_HOSMAN / DAYA_AERO_HOSMAN
PORSI_REDAMAN_LISTRIK = CE0 / REDAMAN
