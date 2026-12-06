# Kelompok 4

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Sistem: Turbin Angin Mikro](https://img.shields.io/badge/Sistem-Turbin%20Angin%20Mikro-green.svg)](#)

| Nama |
|:--|
| Salisa Ahla Putri |
| Sandy Fauzi Amrulloh |
| Fazar Muhammad Fatullah |
| Ananda Aulia Setiawan |
| Hanzalah Jibran |

Kode perhitungan dan model 3D untuk paper **"Optimisasi Momen Inersia Rotor untuk Mempercepat Respons Poros Turbin Angin Mikro pada Angin Lemah"**, mata kuliah Fisika Instrumentasi, Departemen Fisika FMIPA Universitas Padjadjaran.

## Model 3D Turbin

![Model 3D turbin](cad/viewport/turbin_utuh.png)

| Hub dan generator diurai | Tampak depan | Tampak kanan |
| :--: | :--: | :--: |
| ![Generator diurai](cad/viewport/generator_diurai.png) | ![Tampak depan](cad/viewport/tampak_depan.png) | ![Tampak kanan](cad/viewport/tampak_kanan.png) |

Tampak belakang, kiri, atas, dan bawah juga tersedia di folder `cad/viewport`.

## Simulasi Respons Poros Turbin Angin Mikro

Turbin yang dimodelkan adalah rotor kayu tiga bilah berdiameter 1,8 m rancangan Hugh Piggott yang sudah diuji di terowongan angin oleh Hosman (2012). Turbin dipandang sebagai rantai konversi besaran, yaitu kecepatan angin menjadi torsi, torsi menjadi putaran poros, putaran menjadi GGL generator, lalu GGL menjadi tegangan pada beban. Dari semua tahap tersebut hanya tahap poros yang menyimpan energi, sehingga hanya tahap ini yang dinamik dan berbentuk fungsi alih orde satu $K_m/(\tau_m s + 1)$. Momen inersia rotor $J$ hanya muncul pada konstanta waktu $\tau_m$, maksudnya $J$ menentukan seberapa cepat poros mencapai putaran akhirnya, tetapi tidak mengubah putaran akhir itu sendiri.

Program menghitung $J$ bilah dari geometri terukur, lalu mencari $J$ terkecil yang masih aman secara kekuatan dan kekakuan pada angin ekstrem. Setelah itu respons poros rotor acuan dan rotor teroptimasi dibandingkan, baik dengan fungsi alih linear maupun dengan model taklinear saat ada hembusan angin. Program juga menguji cara mengidentifikasi $J$ dari respons langkah beban, supaya nilai $J$ nantinya dapat diukur pada perangkat.

## Isi perhitungan

| Perhitungan | Keterangan |
|:--|:--|
| Momen inersia bilah | jumlah diskret sembilan elemen dari tali busur dan tebal bilah terukur |
| Konversi tunak | daya, torsi, putaran, GGL, arus, tegangan, dan efisiensi pada angin 4,14 m/s |
| Kekuatan bilah | tegangan lentur takseimbang pada beban ekstrem angin 11 m/s |
| Kekakuan bilah | elemen hingga balok Euler–Bernoulli untuk lendutan ujung dan frekuensi lentur pertama |
| J bilah terkecil | rasio massa jenis terkecil yang masih memberi faktor keamanan 2 |
| Respons poros | fungsi alih, respons langkah, konstanta waktu, dan waktu penetapan 2% |
| Kepekaan terhadap $J_0$ | pengaruh inersia hub, generator, dan blok pangkal yang tidak ikut berubah |
| Hembusan angin | model taklinear dengan kurva $C_p$–λ terukur dan hembusan 1 − cos |
| Identifikasi J | uji langkah beban dan dua cara memperkirakan J dari data putaran |

## Struktur proyek

```text
MicroWindTurbine/
├── README.md                # dokumentasi
├── LICENSE                  # lisensi MIT untuk kode
├── requirements.txt         # daftar dependensi Python
├── main.py                  # titik masuk: menjalankan semua perhitungan dan mencetak hasil
├── src/                     # modul perhitungan
│   ├── parameter.py         # parameter turbin dan data sumber
│   ├── geometri_bilah.py    # profil NACA, tebal terukur, dan momen inersia bilah
│   ├── konversi_tunak.py    # rantai konversi tunak dari angin ke tegangan beban
│   ├── struktur_bilah.py    # tegangan, elemen hingga, dan J bilah terkecil yang aman
│   ├── respons_poros.py     # fungsi alih, respons langkah, dan kepekaan terhadap J_0
│   ├── hembusan.py          # model taklinear dan respons terhadap hembusan angin
│   ├── identifikasi.py      # uji identifikasi J dari respons langkah beban
│   └── ringkasan.py         # gabungan hasil dinamik dan cetak ringkasan
└── cad/                     # model 3D
    ├── stl/                 # model 3D turbin dalam format STL (mm)
    └── viewport/            # gambar tampak model 3D
```

Urutan ketergantungan modul adalah `parameter` → `geometri_bilah` → `konversi_tunak` → `struktur_bilah` → `respons_poros` → `hembusan` → `identifikasi` → `ringkasan`. Setiap modul hanya memakai modul sebelumnya, dan `main.py` memanggil `respons_poros` dan `ringkasan`.

## Kebutuhan sistem

- Python 3.12 (angka pada paper dihasilkan dengan Python 3.12.5)
- NumPy 2.4.6 dan SciPy 1.17.1, sesuai `requirements.txt`
- Tidak memerlukan GPU

Pasang dependensi:

```bash
pip install -r requirements.txt
```

## Cara menjalankan

Dari folder utama repositori:

```bash
python main.py
```

Program tidak memerlukan argumen. Semua angka yang dipakai pada paper dicetak ke terminal, mulai dari konversi tunak, J bilah, tegangan dan lendutan bilah, fungsi alih, waktu penetapan, kepekaan terhadap $J_0$, respons hembusan, sampai hasil uji identifikasi. Untuk lebih detailnya, urutan perhitungannya dapat disimak pada tahapan berikut:

1. `parameter.py` memuat data rotor, generator, gesekan, dan kayu dari sumber.
2. `geometri_bilah.py` menghitung tebal relatif setiap stasiun, luas penampang, massa, dan J bilah acuan.
3. `konversi_tunak.py` memilih beban setara $R_b$, lalu menghitung titik kerja tunak.
4. `struktur_bilah.py` menghitung tegangan dan kekakuan bilah, lalu mencari J terkecil yang masih aman.
5. `respons_poros.py` membentuk fungsi alih untuk J acuan dan J teroptimasi, lalu menghitung respons langkahnya.
6. `hembusan.py` menyelesaikan persamaan gerak taklinear saat ada hembusan angin.
7. `identifikasi.py` menyimulasikan uji langkah beban, lalu memperkirakan J kembali dari datanya.
8. `ringkasan.py` mengumpulkan semua hasil, dan `main.py` mencetaknya.

## Teori singkat

Nomor persamaan di bagian ini sama dengan nomor persamaan pada paper.

### 1. Momen inersia bilah (`geometri_bilah.py`)

$$J = J_{\mathrm{bilah}} + J_0,\qquad J_{\mathrm{bilah}} \approx N_b \sum_{i=1}^{9} \rho_k A_i\, r_i^{2}\,\Delta r,\qquad A_i \approx k\,(t/c)_i\,c_i^{2} \tag{1}$$

dengan $N_b$ = 3 jumlah bilah, $\rho_k$ massa jenis kayu, $A_i$ luas penampang, $r_i$ jari-jari stasiun, $c_i$ tali busur, dan $(t/c)_i$ tebal relatif. Bagian bilah yang berprofil (r = 0,225–0,9 m) dibagi menjadi sembilan elemen selebar Δr = 75 mm, sama dengan stasiun ukur Hosman (2012). Karena $r_i$ berada di tengah setiap elemen, penjumlahan ini sama dengan integrasi aturan titik tengah.

Koefisien luas $k$ didapat dari integral rumus setengah tebal profil NACA empat digit:

$$k = 10\int_0^1 \left(0{,}2969\sqrt{x} - 0{,}1260\,x - 0{,}3516\,x^{2} + 0{,}2843\,x^{3} - 0{,}1036\,x^{4}\right)dx = 0{,}681$$

Integral ini dikerjakan secara analitik, jadi tidak ada galat integrasi numerik. Pada profil yang dipakai di kode, garis lengkung profil menggeser sisi atas dan sisi bawah sama besar, sehingga tidak mengubah luas. Tebal relatif setiap stasiun diambil dengan interpolasi linear (`numpy.interp`) dari enam titik tebal terukur pada r = 150, 300, …, 900 mm. Sisa massa bilah (1 kg dikurangi bagian berprofil) berada di dalam $r_0$ = 0,225 m, sehingga sumbangannya pada J tidak lebih dari $N_b\, m_{\mathrm{pangkal}}\, r_0^{2}$.

**Hasil:** $J_{\mathrm{bilah}}$ = 0,227 kg·m², massa bagian berprofil 326 g per bilah, dan batas atas J blok pangkal 0,102 kg·m².

### 2. Rantai konversi tunak (`konversi_tunak.py`)

$$P_a = \frac{1}{2}\rho A v^{3},\qquad P_{\mathrm{rp}} = C_p P_a = \tau_{\mathrm{rp}}\,\omega \tag{2}$$

$$\lambda = \frac{\omega R}{v},\qquad \tau_{\mathrm{rp}} = \frac{\rho A C_p R}{2\lambda}\,v^{2},\qquad \tau_a = \tau_{\mathrm{rp}} + c_r\,\omega_\lambda \tag{3}$$

$$E_a = K_e\,\omega,\qquad I_a = \frac{E_a}{R_a + R_b},\qquad V = I_a R_b \tag{4}$$

$$\tau_e = K_t I_a = \frac{K_t K_e}{R_a + R_b}\,\omega = c_{e0}\,\omega \tag{5}$$

$C_p$ = 0,26 dan λ = 5,6 adalah puncak kurva $C_p$–λ terukur pada angin 4,14 m/s. Torsi rem prony $\tau_{\mathrm{rp}}$ diukur setelah dikurangi gesekan bantalan hub, jadi gesekan $c_r\omega$ ditambahkan kembali pada $\tau_a$ supaya tidak terhitung dua kali pada neraca torsi poros.

Beban resistor setara $R_b$ dipilih agar putaran tunak tepat berada pada λ terukur. Jika $\tau_a = (c_r + c_{e0})\,\omega_\lambda$, maka $c_{e0} = \tau_{\mathrm{rp}}/\omega_\lambda$, sehingga

$$R_b = \frac{K_e K_t\,\omega_\lambda}{\tau_{\mathrm{rp}}} - R_a$$

lalu nilainya dibulatkan menjadi 4,68 Ω. Setelah itu semua besaran tunak dihitung langsung tanpa iterasi: $\omega = \tau_a/(c_r + c_{e0})$, $P_{\mathrm{beban}} = V I_a$, $P_{\mathrm{gesek}} = c_r\omega^{2}$, $P_{R_a} = I_a^{2}R_a$, dan efisiensi listrik $\eta = P_{\mathrm{beban}}/(\tau_{\mathrm{rp}}\,\omega)$.

**Hasil:** $\tau_a$ = 1,165 N·m, ω = 25,76 rad/s (246 RPM), V = 11,41 V, $P_{\mathrm{beban}}$ = 27,80 W, dan η = 96,7%.

### 3. Dinamika poros dan fungsi alih (`respons_poros.py`)

$$J\,\frac{d\omega}{dt} = \tau_a - c_r\,\omega - c_{e0}\,\omega \tag{6}$$

$$G_m(s) = \frac{\Omega(s)}{T_a(s)} = \frac{K_m}{\tau_m s + 1},\qquad K_m = \frac{1}{c_r + c_{e0}},\qquad \tau_m = \frac{J}{c_r + c_{e0}} \tag{7}$$

$$\omega(t) = K_m \tau_a\left(1 - e^{-t/\tau_m}\right) \tag{8}$$

$$t_{s,2\%} = -\tau_m \ln(0{,}02) \approx 3{,}912\,\tau_m \tag{9}$$

$$G(s) = \frac{V(s)}{T_a(s)} = \frac{K_m K_e\,R_b/(R_a + R_b)}{\tau_m s + 1} \tag{10}$$

Persamaan (6) adalah neraca torsi poros. Transformasi Laplace-nya dengan ω(0) = 0 memberi fungsi alih orde satu (7), dan respons terhadap torsi yang naik secara langkah adalah Persamaan (8). Generator dan beban tidak menyimpan energi, sehingga fungsi alih total (10) hanya berupa $G_m(s)$ yang dikalikan faktor tetap.

Di kode, $G_m(s)$ dan $G(s)$ dibuat sebagai objek `scipy.signal.TransferFunction`, lalu respons langkahnya dihitung dengan `signal.step` pada 25.001 titik waktu (0–25 s, langkah 1 ms). Hasil numerik ini dibandingkan dengan Persamaan (8), dan selisih terbesarnya ikut dicetak. $\tau_m$ dan $t_{s,2\%}$ juga dibaca langsung dari kurva, yaitu waktu saat respons pertama kali mencapai 63,2% dan 98% nilai akhirnya, dengan interpolasi linear di antara dua titik waktu terdekat.

### 4. Kekuatan dan kekakuan bilah (`struktur_bilah.py`)

Beban ekstrem diambil pada angin U = 11 m/s dengan λ = 8 dan koefisien gaya dorong terbesar $C_T$ = 1,133 dari Hosman (2012). Gaya tangensial diambil dari batas Betz ($C_p$ = 16/27) sebagai batas atas, dan berat bilah diambil pada posisi mendatar.

$$T = \frac{1}{2}\rho U^{2} A C_T,\qquad \frac{dT}{dr} = \frac{2T\,r}{N_b\left(R^{2} - r_0^{2}\right)},\qquad M_a(r) = \int_{r}^{R}\left(r' - r\right)\frac{dT}{dr'}\,dr' \tag{11}$$

$$\sigma = \frac{F_c}{A_p} - \frac{\left(M_a I_{bb} - M_b I_{ab}\right)a + \left(M_b I_{aa} - M_a I_{ab}\right)b}{I_{aa} I_{bb} - I_{ab}^{2}},\qquad F_c(r) = \int_{r}^{R} \rho_k A_p\,\omega^{2} r'\,dr',\qquad SF = \frac{\sigma_u}{\sigma_{\mathrm{maks}}} \tag{12}$$

dengan a searah sumbu rotor, b searah gerak bilah, $A_p$ luas penampang, serta $I_{aa} = \int a^{2}\,dA$, $I_{bb} = \int b^{2}\,dA$, dan $I_{ab} = \int ab\,dA$ terhadap titik berat penampang.

**Momen lentur.** Beban per satuan panjang berbentuk $q = k_q r$, sehingga integral momen pada Persamaan (11) dapat dikerjakan secara analitik:

$$M(r) = k_q\left[\frac{R^{3} - r^{3}}{3} - \frac{r\left(R^{2} - r^{2}\right)}{2}\right]$$

Momen tangensial $M_b$ dihitung dengan cara yang sama dari torsi Betz per bilah, lalu ditambah atau dikurangi momen berat. Gaya sentrifugal $F_c$ dan momen berat dijumlahkan per elemen untuk elemen-elemen di luar titik tinjau.

**Sifat penampang.** Profil NACA dengan tebal terukur dibentuk dari 400 titik keliling berjarak kosinus (lebih rapat di tepi depan dan tepi belakang), lalu diputar sebesar sudut tali busurnya. Luas, titik berat, dan momen kedua luasnya dihitung dengan rumus poligon dari teorema Green. Dengan $s_i = a_i b_{i+1} - a_{i+1} b_i$:

$$A_p = \frac{1}{2}\sum_i s_i,\qquad \bar{a} = \frac{\sum_i \left(a_i + a_{i+1}\right)s_i}{6A_p},\qquad I_{aa} = \frac{1}{12}\sum_i \left(a_i^{2} + a_i a_{i+1} + a_{i+1}^{2}\right)s_i - A_p\,\bar{a}^{2}$$

$I_{bb}$ dan $I_{ab}$ dihitung dengan bentuk yang serupa.

**Tegangan.** Persamaan (12) berasal dari kesetimbangan momen penampang. Tegangan dimisalkan linear, $\sigma = F_c/A_p + c_1 a + c_2 b$, lalu $c_1$ dan $c_2$ dipilih agar $\int \sigma a\,dA = -M_a$ dan $\int \sigma b\,dA = -M_b$. Tegangan dihitung di semua titik keliling pada tepi dalam setiap elemen, untuk dua arah berat, lalu diambil nilai mutlak terbesarnya.

**Elemen hingga.** Bilah dimodelkan sebagai balok Euler–Bernoulli yang terjepit di $r_0$ = 0,225 m dan dibagi menjadi 90 elemen (10 elemen per stasiun, L = 7,5 mm) dengan fungsi bentuk Hermite kubik. Setiap simpul punya dua derajat kebebasan, yaitu lendutan dan sudut. Matriks kekakuan, matriks massa konsisten, dan gaya simpul setara untuk beban terbagi linear $q_1 \to q_2$ pada setiap elemen adalah

$$\mathbf{k}_e = \frac{E I_{\min}}{L^{3}}\begin{bmatrix}12 & 6L & -12 & 6L\\ 6L & 4L^{2} & -6L & 2L^{2}\\ -12 & -6L & 12 & -6L\\ 6L & 2L^{2} & -6L & 4L^{2}\end{bmatrix},\qquad \mathbf{m}_e = \frac{\rho_k A_p L}{420}\begin{bmatrix}156 & 22L & 54 & -13L\\ 22L & 4L^{2} & 13L & -3L^{2}\\ 54 & 13L & 156 & -22L\\ -13L & -3L^{2} & -22L & 4L^{2}\end{bmatrix}$$

$$\mathbf{f}_e = \frac{L}{60}\begin{bmatrix}21q_1 + 9q_2\\ L\left(3q_1 + 2q_2\right)\\ 9q_1 + 21q_2\\ -L\left(2q_1 + 3q_2\right)\end{bmatrix}$$

$I_{\min}$ adalah nilai eigen terkecil dari matriks $\begin{bmatrix}I_{aa} & I_{ab}\\ I_{ab} & I_{bb}\end{bmatrix}$ (`numpy.linalg.eigvalsh`). Setelah semua elemen dirakit dan dua derajat kebebasan di pangkal dibuat nol, lendutan ujung didapat dari sistem linear $\mathbf{K}\mathbf{u} = \mathbf{F}$ (`numpy.linalg.solve`), dan frekuensi lentur pertama dari masalah nilai eigen umum $\mathbf{K}\boldsymbol{\phi} = \omega^{2}\mathbf{M}\boldsymbol{\phi}$ (`scipy.linalg.eigh`), yaitu $f_1 = \omega_1/2\pi$. Lendutan dihitung untuk dua beban, yaitu gaya dorong ekstrem dan beban uji 1,2 kg di ujung bilah, sama seperti uji lendutan bilah SB-7 oleh Hosman (2012).

**J bilah terkecil.** Bilah teroptimasi dianggap punya bentuk luar yang sama dan dibuat dari bahan pejal yang massa jenisnya k kali kayu, dengan kekuatan spesifik dan kekakuan spesifik yang sama ($\sigma_u$ = k × 89 MPa dan E = k × 13.500 MPa). Nilai k terkecil dicari sebagai akar SF(k) − 2 = 0 dengan metode Brent (`scipy.optimize.brentq`, gabungan bagi dua, secant, dan interpolasi kuadrat balik) pada selang 0,05–1 dengan toleransi $10^{-10}$. Setelah itu dua syarat kekakuan diperiksa, yaitu $f_1$ tidak di bawah frekuensi 3P dan lendutan beban uji tidak lebih dari 40 mm. Karena $f_1 \propto \sqrt{E}$ dan lendutan ∝ 1/E, modulus elastisitas minimum dapat dihitung langsung dari hasil pada k tersebut.

**Hasil:** Pada bilah acuan, $\sigma_{\mathrm{maks}}$ = 8,69 MPa di r = 0,45 m dan SF = 10,24. SF = 2 tercapai pada k = 0,200, sehingga J bilah terkecil adalah 0,045 kg·m² (massa jenis 108 kg/m³ dan $\sigma_u$ 17,80 MPa). Tegangan terbesarnya justru sedikit naik menjadi 8,90 MPa di r = 0,525 m, karena tarikan sentrifugal yang tadinya mengurangi tegangan tekan ikut mengecil. $f_1$ tetap 50,85 Hz, di atas 3P = 46,69 Hz, dan lendutan beban uji 28,71 mm, sehingga yang membatasi J adalah kekuatan. Modulus elastisitas minimumnya 2.276 MPa.

### 5. Perbandingan respons dan kepekaan terhadap $J_0$ (`respons_poros.py`)

$$\frac{t_{s,\mathrm{acuan}} - t_{s,\mathrm{opt}}}{t_{s,\mathrm{acuan}}} = \frac{J_{\mathrm{acuan}} - J_{\mathrm{opt}}}{J_{\mathrm{acuan}} + J_0} \tag{13}$$

$$E_k = \frac{1}{2} J \omega^{2} \tag{14}$$

$J_0$ adalah inersia hub, kedua piringan generator, dan blok pangkal bilah, yang tidak berubah ketika bilah diganti. Selisih waktu penetapan tidak bergantung pada $J_0$, tetapi persentase penurunannya mengecil ketika $J_0$ membesar. Kode menghitungnya langsung dari rumus untuk $J_0$ = 0; 0,1; dan 0,2 kg·m².

**Hasil:** $K_m$ = 22,10 (rad/s)/(N·m) dan G(0) = 9,79 V/(N·m) untuk kedua rotor. $\tau_m$ turun dari 5,02 s menjadi 1,00 s, dan $t_{s,2\%}$ dari 19,65 s menjadi 3,93 s (turun 80,0%). Dengan $J_0$ = 0,1 dan 0,2 kg·m², penurunannya menjadi 55,6% dan 42,6%. Energi kinetik pada putaran tunak turun dari 75,38 J menjadi 15,08 J.

### 6. Model taklinear dan hembusan angin (`hembusan.py`)

$$J\,\frac{d\omega}{dt} = \tau_a - \left(c_r + c_{e0}\right)\omega,\qquad \tau_a = \frac{1}{2}\rho A R\,v^{2}\,\frac{C_p(\lambda)}{\lambda} + c_r\,\omega,\qquad \lambda = \frac{\omega R}{v} \tag{15}$$

$$\tau_{\mathrm{ef}} = \frac{J}{c_r + c_{e0} + c_a},\qquad c_a = -\frac{\partial \tau_a}{\partial \omega}$$

$$v(t) = v_0 + \frac{\Delta v}{2}\left[1 - \cos\frac{2\pi\left(t - t_0\right)}{T_h}\right],\qquad t_0 \le t \le t_0 + T_h \tag{16}$$

Fungsi alih pada bagian 3 memakai torsi angin yang tetap. Saat angin berubah, torsi angin bergantung pada λ, jadi persamaan geraknya menjadi taklinear seperti Persamaan (15). Perhitungannya sebagai berikut:

- **Kurva $C_p$–λ.** Sebanyak 34 titik hasil digitasi kurva terukur Hosman (2012) pada λ = 5,10–8,40 didekati dengan polinomial derajat tiga secara kuadrat terkecil (`numpy.polyfit`).
- **Putaran seimbang.** Akar $\tau_a(v, \omega) - (c_r + c_{e0})\,\omega = 0$ dicari dengan metode Brent (`brentq`) pada rentang λ kurva.
- **Kemiringan torsi.** $c_a$ dihitung dengan turunan numerik beda tengah:

$$c_a \approx -\frac{\tau_a(\omega + h) - \tau_a(\omega - h)}{2h},\qquad h = 10^{-4}\,\omega$$

- **Persamaan gerak.** Persamaan (15) diselesaikan dengan metode Runge–Kutta orde 4(5) berlangkah adaptif (Dormand–Prince, metode bawaan `scipy.integrate.solve_ivp`). Toleransi relatif dan absolutnya $10^{-9}$, langkah maksimum 0,01 s, dan hasil dicatat setiap 5 ms selama 20 s. Hembusan pada Persamaan (16) memakai $v_0$ = 4,14 m/s, Δv = 0,5 m/s, $t_0$ = 2 s, dan $T_h$ = 6 s.
- **Kuasi-tunak (J → 0).** Pada batas ini poros dianggap selalu berada pada putaran seimbangnya, jadi putaran seimbang dicari ulang untuk kecepatan angin di setiap titik waktu.
- **Daya dan energi.** Daya beban adalah $P = (K_e\omega)^{2}R_b/(R_a + R_b)^{2}$, dan energinya $\int P\,dt$ dihitung dengan aturan trapesium (`scipy.integrate.trapezoid`).

**Hasil:** Putaran seimbang pada 4,14 m/s adalah 25,81 rad/s (λ = 5,61), hampir sama dengan model linear. $\tau_{\mathrm{ef}}$ = 2,45 s untuk rotor acuan dan 0,49 s untuk rotor teroptimasi. Puncak daya beban tertinggal 1,27 s dan 0,39 s dari puncak daya kuasi-tunak, sedangkan energi selama 20 s hampir sama, yaitu 588,3 J, 589,6 J, dan 589,8 J untuk keadaan kuasi-tunak.

### 7. Identifikasi J (`identifikasi.py`)

$$J = \tau_{\mathrm{ukur}}\left(c_r + c_{e1} + c_a\right),\qquad c_{e1} = \frac{K_t K_e}{R_a + R_{b1}} \tag{17}$$

Pada angin tetap, hambatan beban dinaikkan secara langkah dari 4,68 Ω menjadi $R_{b1}$ = 5,3 Ω. Arus turun, torsi lawan generator mengecil, lalu poros berputar lebih cepat menuju putaran yang baru. Respons ini disimulasikan dengan model taklinear (Runge–Kutta orde 4(5), toleransi $10^{-10}$) dan dicuplik 50 Hz selama 15 s sebagai pengganti data ukur. Dari data ini J diperkirakan kembali dengan dua cara:

1. **Cara pertama.** Kurva $\omega(t) = \omega_\infty - (\omega_\infty - \omega_0)\,e^{-t/\tau}$ dicocokkan dengan kuadrat terkecil taklinear (Levenberg–Marquardt, `scipy.optimize.curve_fit`) untuk mendapat τ, lalu J dihitung dengan Persamaan (17). $c_a$ dihitung dengan beda tengah pada putaran akhir.
2. **Cara kedua.** J dicari langsung dengan meminimumkan $\sum_n \left[\omega_{\mathrm{model}}(t_n; J) - \omega_n\right]^{2}$. Setiap nilai J yang dicoba memerlukan satu kali penyelesaian persamaan gerak. Pencarian memakai metode Brent berbatas (`scipy.optimize.minimize_scalar` dengan `method="bounded"`) pada selang 0,5–2 kali J hasil cara pertama, dengan toleransi $10^{-9}$ kg·m².

**Hasil:** Cara pertama memberi J = 0,237 dan 0,047 kg·m², atau 4,4% dan 3,9% lebih besar daripada J sebenarnya, karena torsi angin tidak berubah linear terhadap putaran selama titik kerja berpindah. Cara kedua memberi J kembali tepat, tetapi hal ini hanya menunjukkan bahwa caranya tidak bias, karena datanya berasal dari model yang sama dan tanpa derau. Derau sensor dan ketidakpastian kurva $C_p$ belum dimasukkan.

### Pilihan metode numerik

| Komponen | Pendekatan | Modul |
|:--|:--|:--|
| J bilah | jumlah diskret aturan titik tengah, 9 elemen | `geometri_bilah.py` |
| Koefisien luas NACA | integral analitik | `geometri_bilah.py` |
| Tebal relatif | interpolasi linear (`numpy.interp`) | `geometri_bilah.py` |
| Sifat penampang | rumus poligon (teorema Green), 400 titik berjarak kosinus; $I_{\min}$ dengan `numpy.linalg.eigvalsh` | `struktur_bilah.py` |
| Tegangan | lentur takseimbang, momen beban diintegralkan secara analitik | `struktur_bilah.py` |
| Lendutan dan $f_1$ | elemen hingga Euler–Bernoulli, 90 elemen Hermite kubik; `numpy.linalg.solve` dan `scipy.linalg.eigh` | `struktur_bilah.py` |
| k terkecil | metode Brent (`brentq`), toleransi $10^{-10}$ | `struktur_bilah.py` |
| Respons langkah | `scipy.signal.step`, 25.001 titik; interpolasi linear untuk $\tau_m$ dan $t_{s,2\%}$ | `respons_poros.py` |
| Kurva $C_p$–λ | polinomial derajat 3, kuadrat terkecil (`numpy.polyfit`) | `hembusan.py` |
| Putaran seimbang | metode Brent (`brentq`) | `hembusan.py` |
| $c_a$ | beda tengah, $h = 10^{-4}\,\omega$ | `hembusan.py` |
| Persamaan gerak taklinear | Runge–Kutta 4(5) Dormand–Prince (`solve_ivp`), toleransi $10^{-9}$ | `hembusan.py` |
| Energi | aturan trapesium (`trapezoid`) | `hembusan.py` |
| Identifikasi cara pertama | Levenberg–Marquardt (`curve_fit`) | `identifikasi.py` |
| Identifikasi cara kedua | Runge–Kutta 4(5) (toleransi $10^{-10}$) dan Brent berbatas (`minimize_scalar`) | `identifikasi.py` |

## Pengujian dan validasi

Repositori ini tidak memiliki folder pengujian terpisah. Pemeriksaan dilakukan di dalam perhitungan, dan hasilnya ikut dicetak oleh `main.py`:

- Respons langkah dari `signal.step` dibandingkan dengan solusi analitik Persamaan (8). Selisihnya paling besar 1,4 × 10⁻¹¹ % dari putaran akhir.
- $\tau_m$ dan $t_{s,2\%}$ yang dibaca dari kurva sama dengan hasil Persamaan (7) dan (9) sampai empat desimal.
- Luas penampang stasiun pertama dari rumus $k\,(t/c)\,c^{2}$ adalah 1.921,9 mm², sedangkan dari poligon 400 titik 1.921,8 mm².
- Galat terbesar polinomial $C_p$ terhadap 34 titik data adalah 0,00011.
- λ selama simulasi hembusan diperiksa agar tetap di dalam rentang kurva $C_p$ (5,10–8,40). Jika keluar, program berhenti dengan `RuntimeError`.
- Pada uji identifikasi, cara kedua memberi kembali J model dengan galat 0,00000% (lima desimal yang dicetak), sehingga penyelesaian persamaan gerak dan pencarian J saling konsisten.

Cuplikan keluaran `python main.py`:

```text
A = 2.5447 m2, ce0 = 0.043340, B = 0.045240, Km = 22.104
tau_rp = 1.1163 N.m (faktor 0.06513 v^2), tau_a = 1.1652 N.m, P_rp = 28.755 W, R_b = 4.68 ohm
omega = 25.756 rad/s = 246.0 RPM, lambda tunak = 5.60
...
k minimum = 0.2000, J optimasi = 0.04545
E syarat: frekuensi 2276 MPa, lendutan 1938 MPa
...
== acuan: G_m(s) = 22.104 / (5.0233 s + 1), G(s) = 9.789 / (5.0233 s + 1)
   tau rumus 5.0233 s | tau kurva 5.0233 s | ts rumus 19.6511 s | ts kurva 19.6511 s | selisih kurva-rumus maks 1.4e-11%
== teroptimasi: G_m(s) = 22.104 / (1.0048 s + 1), G(s) = 9.789 / (1.0048 s + 1)
   tau rumus 1.0048 s | tau kurva 1.0048 s | ts rumus 3.9306 s | ts kurva 3.9306 s | selisih kurva-rumus maks 7.0e-12%
```

## Hasil utama

| Besaran | Bilah acuan (kayu) | Bilah teroptimasi |
| --- | --- | --- |
| J bilah (kg·m²) | 0,227 | 0,045 |
| Massa bagian berprofil per bilah (g) | 326 | 65 |
| Tegangan terbesar σ_maks (MPa) | 8,69 | 8,90 |
| Faktor keamanan SF | 10,24 | 2,00 |
| Frekuensi lentur pertama f₁ (Hz) | 50,85 | 50,85 |
| Konstanta waktu poros τ_m (s) | 5,02 | 1,00 |
| Waktu penetapan 2% (s) | 19,65 | 3,93 |
| Faktor konversi torsi → putaran ((rad/s)/(N·m)) | 22,10 | 22,10 |
| Tunda puncak daya saat hembusan (s) | 1,27 | 0,39 |

Semua angka adalah hasil model pada angin 4,14 m/s dan belum diuji pada perangkat. Bilah teroptimasi masih berupa syarat sifat bahan, bukan bahan tertentu.

## Berkas model 3D

Folder `cad/stl` berisi model turbin dalam format STL biner, satuan milimeter, pada posisi rakitan. Sumbu X searah sumbu rotor dan menunjuk ke arah datangnya angin, Y ke samping, dan Z ke atas. Titik nol berada di sumbu menara pada permukaan tanah, dan sumbu rotor berada pada ketinggian 1.600 mm.

- `rakitan_turbin.stl` berisi seluruh turbin dalam satu berkas.
- Berkas lain berisi satu jenis bagian, misalnya `bilah.stl` (tiga bilah), `stator.stl`, `kumparan.stl` (enam kumparan), dan `menara.stl`.

Setiap berkas sudah diperiksa tertutup (tanpa tepi terbuka) dan manifold, sehingga dapat dibuka di perangkat lunak CAD atau slicer. Beberapa hal perlu diperhatikan:

- Penampang bilah memakai profil rancangan NACA 4415 dan 4412. Momen inersia bilah pada simulasi dihitung dari tebal hasil ukur yang lebih tebal, sehingga volume `bilah.stl` tidak dipakai untuk menghitung J.
- Ukuran blok pangkal bilah, hub, generator, ekor, dan menara tidak dilaporkan sumber, sehingga bagian tersebut hanya bentuk sederhana untuk ilustrasi.

## Referensi

1. N. Hosman, *Performance analysis and improvement of a small locally produced wind turbine for developing countries*, Master of Science Thesis, Faculty of Aerospace Engineering, Delft University of Technology, 2012. Geometri dan tebal bilah, kurva $C_p$–λ dan $C_T$–λ, data generator, dan susunan hub diambil dari sumber ini.
2. Forest Products Laboratory, *Wood Handbook: Wood as an Engineering Material*, General Technical Report FPL-GTR-190, USDA Forest Service, 2010. Berat jenis kayu Douglas-fir.
3. R. P. Brent, *Algorithms for Minimization without Derivatives*, Prentice-Hall, 1973.
4. J. R. Dormand dan P. J. Prince, "A family of embedded Runge-Kutta formulae", *Journal of Computational and Applied Mathematics*, vol. 6, no. 1, 1980.
5. P. Virtanen dkk., "SciPy 1.0: fundamental algorithms for scientific computing in Python", *Nature Methods*, vol. 17, 2020.

## Kontak

Sandy Fauzi Amrulloh (sandy24001@mail.unpad.ac.id)

## Lisensi

- Kode di `main.py` dan `src/` berlisensi MIT (lihat `LICENSE`).
- Model 3D dan gambar tampak di `cad/` berlisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.id): boleh dipakai dan diubah dengan menyebut sumbernya.

Lisensi ini hanya mencakup karya kelompok ini. Data geometri bilah, kurva $C_p$–λ, dan data generator tetap milik sumber aslinya (Hosman, 2012) dan perlu dirujuk ke sumber tersebut.
