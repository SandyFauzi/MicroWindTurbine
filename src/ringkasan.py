"""Gabungan hasil simulasi dinamik dan ringkasan cetak semua angka yang dipakai pada paper.

Dipanggil oleh main.py di folder utama repositori.
"""

import numpy as np

from parameter import LUAS
from geometri_bilah import (
    J_BILAH_KAYU,
    J_PANGKAL_MAKS,
    KOEFISIEN_LUAS,
    MASSA_BILAH_KAYU,
    MASSA_PANGKAL,
    STASIUN,
)
from konversi_tunak import (
    ARUS_TUNAK,
    CE0,
    DAYA_BEBAN,
    DAYA_GESEK,
    DAYA_POROS_LAMBDA,
    DAYA_POROS_TUNAK,
    DAYA_RA,
    EFISIENSI_LISTRIK,
    FAKTOR_PEMBAGI,
    FAKTOR_TORSI,
    FAKTOR_TOTAL,
    FAKTOR_V_PER_OMEGA,
    GGL_TUNAK,
    KM,
    LAMBDA_TUNAK,
    N_TUNAK,
    OMEGA_TUNAK,
    RB,
    REDAMAN,
    TEGANGAN_TUNAK,
    TORSI,
    TORSI_UKUR,
)
from struktur_bilah import (
    DORONG_EKSTREM,
    DORONG_PER_BILAH,
    E_SYARAT_FREKUENSI,
    E_SYARAT_LENDUTAN,
    FREKUENSI_3P,
    J_ACUAN,
    J_OPTIMASI,
    OMEGA_EKSTREM,
    PENAMPANG,
    RASIO_MINIMUM,
    STRUKTUR_ACUAN,
    STRUKTUR_OPTIMASI,
    TEGANGAN_ACUAN,
    TORSI_BETZ_PER_BILAH,
)
from respons_poros import (
    ACUAN,
    KEPEKAAN,
    OPTIMASI,
    PEMBANDING,
    PERSEN_TS,
    SELISIH_TS,
)
from hembusan import (
    CA_SEIMBANG,
    GALAT_CP_MAKS,
    KOEFISIEN_CP,
    LAMBDA_KURVA_MAKS,
    LAMBDA_KURVA_MIN,
    LAMBDA_SEIMBANG,
    OMEGA_SEIMBANG,
    ringkas_hembusan,
    simulasi_hembusan,
    simulasi_kuasi_tunak,
)
from identifikasi import uji_identifikasi


def hitung_dinamika_tambahan():
    kuasi = simulasi_kuasi_tunak()
    hembusan = {
        "acuan": simulasi_hembusan(J_ACUAN),
        "teroptimasi": simulasi_hembusan(J_OPTIMASI),
    }
    for nama, hasil in hembusan.items():
        hasil["ringkas"] = ringkas_hembusan(hasil, kuasi)
        terlalu_rendah = hasil["ringkas"]["lambda_min"] < LAMBDA_KURVA_MIN
        terlalu_tinggi = hasil["ringkas"]["lambda_maks"] > LAMBDA_KURVA_MAKS
        if terlalu_rendah or terlalu_tinggi:
            raise RuntimeError(f"λ simulasi hembusan {nama} keluar dari rentang kurva C_p")
    identifikasi = {
        "acuan": uji_identifikasi(J_ACUAN),
        "teroptimasi": uji_identifikasi(J_OPTIMASI),
    }
    return {"kuasi": kuasi, "hembusan": hembusan, "identifikasi": identifikasi}


def cetak_ringkasan():
    print(f"A = {LUAS:.4f} m2, ce0 = {CE0:.6f}, B = {REDAMAN:.6f}, Km = {KM:.3f}")
    print(
        f"tau_rp = {TORSI_UKUR:.4f} N.m (faktor {FAKTOR_TORSI:.5f} v^2), "
        f"tau_a = {TORSI:.4f} N.m, P_rp = {DAYA_POROS_LAMBDA:.3f} W, R_b = {RB:.2f} ohm"
    )
    print(
        f"omega = {OMEGA_TUNAK:.3f} rad/s = {N_TUNAK:.1f} RPM, "
        f"lambda tunak = {LAMBDA_TUNAK:.2f}"
    )
    print(
        f"Ea = {GGL_TUNAK:.3f} V, Ia = {ARUS_TUNAK:.4f} A, "
        f"V = {TEGANGAN_TUNAK:.3f} V, P_beban = {DAYA_BEBAN:.3f} W"
    )
    print(
        f"P_aero = {DAYA_POROS_TUNAK:.3f} W, P_gesek = {DAYA_GESEK:.3f} W, "
        f"P_Ra = {DAYA_RA:.3f} W, efisiensi = {EFISIENSI_LISTRIK * 100.0:.1f}%"
    )
    print(
        f"pembagi = {FAKTOR_PEMBAGI:.4f}, V/omega = {FAKTOR_V_PER_OMEGA:.4f}, "
        f"total = {FAKTOR_TOTAL:.3f} V/(N.m)"
    )
    print("t/c terukur:", [round(stasiun["tc"], 4) for stasiun in STASIUN])
    print(
        f"J bilah = {J_BILAH_KAYU:.5f} kg m2, "
        f"massa berprofil = {MASSA_BILAH_KAYU * 1000:.1f} g, "
        f"massa pangkal = {MASSA_PANGKAL * 1000:.0f} g, "
        f"J pangkal maks = {J_PANGKAL_MAKS:.4f}"
    )

    stasiun_pangkal = STASIUN[0]
    luas_rumus = KOEFISIEN_LUAS * stasiun_pangkal["tc"] * stasiun_pangkal["c"] ** 2
    print(
        f"luas rumus vs poligon stasiun 1: {luas_rumus * 1e6:.1f} "
        f"vs {PENAMPANG[0]['A'] * 1e6:.1f} mm2"
    )
    print(
        f"beban ekstrem: omega {OMEGA_EKSTREM:.2f} rad/s, T {DORONG_EKSTREM:.1f} N, "
        f"T/bilah {DORONG_PER_BILAH:.2f} N, torsi Betz/bilah {TORSI_BETZ_PER_BILAH:.2f} N.m, "
        f"3P {FREKUENSI_3P:.2f} Hz"
    )

    for baris in TEGANGAN_ACUAN:
        print(
            f"  r={baris['r_tepi']:.4f}"
            f" M_dorong={baris['momen_dorong']:6.2f}"
            f" M_tang={baris['momen_tangensial']:5.2f}"
            f" M_berat={baris['momen_berat']:5.2f}"
            f" sig_c={baris['tegangan_sentrifugal'] / 1e6:5.2f}"
            f" sig_maks={baris['tegangan_maks'] / 1e6:6.2f} MPa"
        )

    daftar_struktur = (
        ("struktur acuan", STRUKTUR_ACUAN),
        ("struktur optimasi", STRUKTUR_OPTIMASI),
    )
    for nama, data in daftar_struktur:
        ringkas = {}
        for kunci, nilai in data.items():
            if abs(nilai) < 1e3:
                ringkas[kunci] = round(float(nilai), 5)
            else:
                ringkas[kunci] = f"{nilai:.4g}"
        print(nama, ringkas)

    print(f"k minimum = {RASIO_MINIMUM:.4f}, J optimasi = {J_OPTIMASI:.5f}")
    print(
        f"E syarat: frekuensi {E_SYARAT_FREKUENSI / 1e6:.0f} MPa, "
        f"lendutan {E_SYARAT_LENDUTAN / 1e6:.0f} MPa"
    )

    for nama, data in (("acuan", ACUAN), ("optimasi", OPTIMASI), ("cr turun", PEMBANDING)):
        print(nama, {kunci: round(nilai, 4) for kunci, nilai in data.items()})

    print(f"ts turun {SELISIH_TS:.2f} s ({PERSEN_TS:.1f}%)")
    for baris in KEPEKAAN:
        print(
            f"  J0={baris['J0']:.2f}: ts {baris['ts_acuan']:.2f} -> "
            f"{baris['ts_optimasi']:.2f} s ({baris['persen']:.1f}%)"
        )

    print(f"Cp fit koef {KOEFISIEN_CP}, galat maks {GALAT_CP_MAKS:.5f}")
    print(
        f"seimbang omega {OMEGA_SEIMBANG:.3f}, lambda {LAMBDA_SEIMBANG:.3f}, "
        f"c_a {CA_SEIMBANG:.6f}"
    )


def cetak_fungsi_alih(hasil_respons):
    data_rotor = (
        ("acuan", ACUAN),
        ("teroptimasi", OPTIMASI),
        ("pembanding", PEMBANDING),
    )
    for nama, ringkasan in data_rotor:
        hasil = hasil_respons[nama]
        print(
            f"== {nama}: G_m(s) = {hasil['penguatan_poros']:.3f} / "
            f"({ringkasan['tau']:.4f} s + 1), "
            f"G(s) = {hasil['penguatan_total']:.3f} / ({ringkasan['tau']:.4f} s + 1)"
        )
        print(
            f"   tau rumus {ringkasan['tau']:.4f} s | tau kurva {hasil['tau_kurva']:.4f} s"
            f" | ts rumus {ringkasan['ts']:.4f} s | ts kurva {hasil['ts_kurva']:.4f} s"
            f" | selisih kurva-rumus maks {100.0 * hasil['selisih_relatif']:.1e}%"
        )


def cetak_dinamika_tambahan(dinamika):
    kuasi = dinamika["kuasi"]
    print(
        f"kuasi-tunak: energi {kuasi['energi']:.3f} J, "
        f"lambda {np.min(kuasi['lambda']):.3f}-{np.max(kuasi['lambda']):.3f}"
    )

    for nama, hasil in dinamika["hembusan"].items():
        rincian = ", ".join(f"{kunci} {nilai:.4f}" for kunci, nilai in hasil["ringkas"].items())
        print(f"hembusan {nama}: tau_linear {hasil['tau_linear']:.3f} s, {rincian}")

    for nama, hasil in dinamika["identifikasi"].items():
        rincian = ", ".join(f"{kunci} {nilai:.5f}" for kunci, nilai in hasil.items())
        print(f"identifikasi {nama}: {rincian}")
