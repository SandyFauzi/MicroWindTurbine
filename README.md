# Kelompok 4

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Sistem: Turbin Angin Mikro](https://img.shields.io/badge/Sistem-Turbin%20Angin%20Mikro-green.svg)](#)

| Nama |
| :--- |
| Salisa Ahla Putri |
| Sandy Fauzi Amrulloh |
| Fazar Muhammad Fatullah |
| Ananda Aulia Setiawan |
| Hanzalah Jibran |

Repositori ini memuat kode perhitungan dan model 3D untuk paper **"Optimisasi Momen Inersia Rotor untuk Mempercepat Respons Poros Turbin Angin Mikro pada Angin Lemah"** pada mata kuliah Fisika Instrumentasi, Departemen Fisika FMIPA Universitas Padjadjaran.

## Model 3D Turbin

![Model 3D turbin](cad/viewport/turbin_utuh.png)

| Hub dan generator diurai | Tampak depan | Tampak kanan |
| :---: | :---: | :---: |
| ![Generator diurai](cad/viewport/generator_diurai.png) | ![Tampak depan](cad/viewport/tampak_depan.png) | ![Tampak kanan](cad/viewport/tampak_kanan.png) |

Gambar tampak lainnya (belakang, kiri, atas, dan bawah) juga tersedia di folder `cad/viewport`.

## Simulasi Respons Poros Turbin Angin Mikro

Turbin yang dimodelkan adalah rotor kayu tiga bilah berdiameter 1,8 m rancangan Hugh Piggott yang sebelumnya sudah diuji di terowongan angin oleh Hosman (2012). Di dalam analisis ini, sistem turbin ditelusuri sebagai rantai konversi besaran dari input sampai output: kecepatan angin diubah menjadi torsi rotor, lalu torsi memutar poros, putaran poros membangkitkan GGL pada generator, dan GGL tersebut akhirnya menghasilkan tegangan pada hambatan beban. Dari semua tahapan itu, hanya tahap poros yang menyimpan energi gerak, sehingga hanya bagian poros yang bersifat dinamik dan berbentuk fungsi alih orde satu $K_m/(\tau_m s + 1)$. Momen inersia rotor $J$ hanya muncul di dalam konstanta waktu $\tau_m$, maksudnya nilai $J$ hanya mengatur seberapa cepat poros mengejar putaran akhirnya dan tidak mengubah besar putaran tunak itu sendiri.

Alur program dimulai dengan menghitung $J$ bilah acuan berdasarkan geometri yang terukur, lalu mencari nilai $J$ terkecil yang masih aman dari sisi kekuatan maupun kekakuan saat terkena beban angin ekstrem. Setelah nilai $J$ teroptimasi didapat, respons poros rotor acuan dan rotor teroptimasi dibandingkan memakai fungsi alih linear sekaligus model taklinear ketika ada hembusan angin. Selain itu, program juga menguji cara mengidentifikasi nilai $J$ dari respons langkah beban supaya ke depannya $J$ dapat diperkirakan langsung lewat pengukuran pada perangkat.

## Isi perhitungan

| Perhitungan | Keterangan |
| :--- | :--- |
| Momen inersia bilah | penjumlahan diskret sembilan elemen berdasarkan tali busur dan tebal bilah terukur |
| Konversi tunak | perhitungan daya, torsi, putaran, GGL, arus, tegangan, serta efisiensi pada angin 4,14 m/s |
| Kekuatan bilah | tegangan lentur takseimbang saat menerima beban ekstrem angin 11 m/s |
| Kekakuan bilah | pemodelan elemen hingga balok Euler–Bernoulli untuk lendutan ujung dan frekuensi lentur pertama |
| $J$ bilah terkecil | pencarian rasio massa jenis terkecil yang masih mempertahankan faktor keamanan 2 |
| Respons poros | penyusunan fungsi alih, respons langkah, konstanta waktu, dan waktu penetapan 2% |
| Kepekaan terhadap $J_0$ | pengaruh inersia hub, generator, dan blok pangkal yang nilainya tidak ikut diubah |
| Hembusan angin | simulasi model taklinear dengan kurva $C_p\text{--}\lambda$ terukur dan profil hembusan $1 - \cos$ |
| Identifikasi $J$ | simulasi uji langkah beban beserta dua cara memperkirakan $J$ dari data putaran |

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

Alur ketergantungan antarmodul berjalan berurutan: `parameter` → `geometri_bilah` → `konversi_tunak` → `struktur_bilah` → `respons_poros` → `hembusan` → `identifikasi` → `ringkasan`. Setiap modul hanya mengambil masukan dari modul-modul sebelumnya, lalu `main.py` cukup memanggil `respons_poros` dan `ringkasan` untuk menjalankan keseluruhan proses dan menampilkan hasilnya.

## Kebutuhan sistem

- Python 3.12 (angka-angka di paper dihasilkan menggunakan Python 3.12.5)
- NumPy 2.4.6 dan SciPy 1.17.1, mengikuti daftar di `requirements.txt`
- Tidak membutuhkan GPU

Pasang dependensi dengan perintah berikut:

```bash
pip install -r requirements.txt
```

## Cara menjalankan

Jalankan perintah ini dari folder utama repositori:

```bash
python main.py
```

Program dapat langsung dijalankan tanpa argumen tambahan. Semua angka yang digunakan pada paper akan dicetak ke terminal secara berurutan, mulai dari konversi tunak, $J$ bilah, tegangan dan lendutan bilah, fungsi alih, waktu penetapan, kepekaan terhadap $J_0$, respons hembusan, hingga hasil uji identifikasi. Untuk lebih detailnya, urutan kerja program dapat disimak pada tahapan berikut:

1. `parameter.py` memuat seluruh data rotor, generator, gesekan, dan sifat kayu dari sumber acuan.
2. `geometri_bilah.py` menghitung tebal relatif tiap stasiun, luas penampang, massa bilah, lalu $J$ bilah acuan.
3. `konversi_tunak.py` menentukan nilai beban setara $R_b$, lalu menghitung titik kerja pada kondisi tunak.
4. `struktur_bilah.py` menghitung tegangan dan kekakuan bilah, setelah itu mencari nilai $J$ terkecil yang masih aman.
5. `respons_poros.py` menyusun fungsi alih untuk $J$ acuan dan $J$ teroptimasi, lalu menghitung respons langkah keduanya.
6. `hembusan.py` menyelesaikan persamaan gerak taklinear ketika turbin menerima hembusan angin.
7. `identifikasi.py` menyimulasikan uji langkah beban, lalu mencoba memperkirakan kembali nilai $J$ dari data putaran yang dihasilkan.
8. `ringkasan.py` menghimpun semua hasil perhitungan, lalu `main.py` mencetaknya ke terminal.

## Teori singkat

Penomoran persamaan pada bagian ini disamakan dengan nomor persamaan yang dipakai di paper.

### 1. Momen inersia bilah (`geometri_bilah.py`)

```math
\begin{aligned}
J &= J_{\mathrm{bilah}} + J_0, \\
J_{\mathrm{bilah}} &\approx N_b \sum_{i=1}^{9} \rho_k A_i\, r_i^{2}\,\Delta r, \\
A_i &\approx k\,(t/c)_i\,c_i^{2}
\end{aligned}
\qquad \text{(1)}
```

dengan $N_b = 3$ menyatakan jumlah bilah, $\rho_k$ massa jenis kayu, $A_i$ luas penampang, $r_i$ jari-jari stasiun, $c_i$ panjang tali busur, dan $(t/c)_i$ tebal relatif. Bagian bilah yang berprofil ($r$ = 0,225–0,9 m) dibagi ke dalam sembilan elemen selebar $\Delta r = 75$ mm, mengikuti posisi stasiun ukur pada Hosman (2012). Karena $r_i$ terletak tepat di tengah masing-masing elemen, penjumlahan diskret ini pada dasarnya sama dengan integrasi aturan titik tengah.

Koefisien luas $k$ diperoleh dengan mengintegralkan persamaan setengah tebal profil NACA empat digit:

```math
k = 10\int_0^1 \left(0{,}2969\sqrt{x} - 0{,}1260\,x - 0{,}3516\,x^{2} + 0{,}2843\,x^{3} - 0{,}1036\,x^{4}\right)dx = 0{,}681
```

Karena integral tersebut diselesaikan secara analitik, tidak ada galat integrasi numerik pada nilai $k$. Pada profil yang digunakan di kode, garis lengkung profil menggeser sisi atas dan sisi bawah dengan besar yang sama sehingga luas penampangnya tidak berubah. Nilai tebal relatif pada setiap stasiun dihitung dengan interpolasi linear (`numpy.interp`) dari enam titik tebal terukur pada $r = 150, 300, \dots, 900\text{ mm}$. Sementara itu, sisa massa bilah (1 kg dikurangi massa bagian berprofil) berada di sebelah dalam $r_0 = 0{,}225\text{ m}$, sehingga sumbangannya terhadap $J$ tidak akan melebihi $`N_b\, m_{\mathrm{pangkal}}\, r_0^{2}`$.

**Hasil:** $J_{\mathrm{bilah}} = 0{,}227\text{ kg}\cdot\text{m}^2$, massa bagian berprofil 326 g untuk tiap bilah, dan batas atas $J$ blok pangkal sebesar $0{,}102\text{ kg}\cdot\text{m}^2$.

### 2. Rantai konversi tunak (`konversi_tunak.py`)

```math
P_a = \frac{1}{2}\rho A v^{3}, \qquad P_{\mathrm{rp}} = C_p P_a = \tau_{\mathrm{rp}}\,\omega \qquad \text{(2)}
```

```math
\begin{aligned}
\lambda &= \frac{\omega R}{v}, \qquad \tau_{\mathrm{rp}} = \frac{\rho A C_p R}{2\lambda}\,v^{2}, \\
\tau_a &= \tau_{\mathrm{rp}} + c_r\,\omega_\lambda
\end{aligned}
\qquad \text{(3)}
```

```math
E_a = K_e\,\omega, \qquad I_a = \frac{E_a}{R_a + R_b}, \qquad V = I_a R_b \qquad \text{(4)}
```

```math
\tau_e = K_t I_a = \frac{K_t K_e}{R_a + R_b}\,\omega = c_{e0}\,\omega \qquad \text{(5)}
```

Nilai $C_p = 0{,}26$ dan $\lambda = 5{,}6$ diambil dari puncak kurva $C_p\text{--}\lambda$ hasil pengukuran pada angin 4,14 m/s. Karena torsi rem prony $\tau_{\mathrm{rp}}$ diukur setelah dikurangi gesekan bantalan hub, komponen gesekan $c_r\omega$ perlu ditambahkan lagi ke $\tau_a$ supaya gesekan tidak terhitung dua kali di dalam neraca torsi poros.

Nilai hambatan beban setara $R_b$ ditentukan agar putaran tunak jatuh tepat pada nilai $\lambda$ terukur. Jika $`\tau_a = (c_r + c_{e0})\,\omega_\lambda`$, maka diperoleh $c_{e0} = \tau_{\mathrm{rp}}/\omega_\lambda$, sehingga

```math
R_b = \frac{K_e K_t\,\omega_\lambda}{\tau_{\mathrm{rp}}} - R_a
```

Hasilnya lalu dibulatkan menjadi 4,68 Ω. Setelah nilai $R_b$ ditetapkan, besaran-besaran tunak lainnya dapat dihitung langsung tanpa iterasi, yaitu $\omega = \tau_a/(c_r + c_{e0})$, $P_{\mathrm{beban}} = V I_a$, $P_{\mathrm{gesek}} = c_r\omega^{2}$, $P_{R_a} = I_a^{2}R_a$, dan efisiensi listrik $`\eta = P_{\mathrm{beban}}/(\tau_{\mathrm{rp}}\,\omega)`$.

**Hasil:** $\tau_a = 1{,}165$ N·m, $\omega = 25{,}76$ rad/s (246 RPM), $V = 11{,}41$ V, $P_{\mathrm{beban}} = 27{,}80$ W, dan $`\eta = 96{,}7\%`$.

### 3. Dinamika poros dan fungsi alih (`respons_poros.py`)

```math
J\,\frac{d\omega}{dt} = \tau_a - c_r\,\omega - c_{e0}\,\omega \qquad \text{(6)}
```

```math
\begin{aligned}
G_m(s) &= \frac{\Omega(s)}{T_a(s)} = \frac{K_m}{\tau_m s + 1}, \\
K_m &= \frac{1}{c_r + c_{e0}}, \qquad \tau_m = \frac{J}{c_r + c_{e0}}
\end{aligned}
\qquad \text{(7)}
```

```math
\omega(t) = K_m \tau_a\left(1 - e^{-t/\tau_m}\right) \qquad \text{(8)}
```

```math
t_{s,2\%} = -\tau_m \ln(0{,}02) \approx 3{,}912\,\tau_m \qquad \text{(9)}
```

```math
G(s) = \frac{V(s)}{T_a(s)} = \frac{K_m K_e\,R_b/(R_a + R_b)}{\tau_m s + 1} \qquad \text{(10)}
```

Persamaan (6) menyatakan neraca torsi yang bekerja pada poros. Jika ditransformasikan dengan Laplace pada kondisi awal $\omega(0) = 0$, maka akan didapat fungsi alih orde satu pada Persamaan (7), lalu respons terhadap kenaikan torsi berbentuk langkah mengikuti Persamaan (8). Karena generator dan beban listrik tidak menyimpan energi, fungsi alih total pada Persamaan (10) cukup berupa $G_m(s)$ yang dikalikan sebuah faktor penguatan tetap.

Di dalam kode, $G_m(s)$ dan $G(s)$ dibentuk sebagai objek `scipy.signal.TransferFunction`, lalu respons langkahnya dihitung dengan `signal.step` pada 25.001 titik waktu (rentang 0–25 s dengan selang 1 ms). Hasil numerik tersebut kemudian dicek terhadap Persamaan (8) dan selisih terbesarnya turut dicetak. Nilai $\tau_m$ dan $`t_{s,2\%}`$ juga dibaca langsung dari kurva respons, yaitu waktu saat keluaran pertama kali melewati 63,2% dan 98% dari nilai akhirnya, dengan interpolasi linear di antara dua titik waktu yang mengapitnya.

### 4. Kekuatan dan kekakuan bilah (`struktur_bilah.py`)

Kondisi beban ekstrem ditetapkan pada kecepatan angin $U = 11\text{ m/s}$ dengan $\lambda = 8$ dan koefisien gaya dorong maksimum $C_T = 1{,}133$ yang diambil dari Hosman (2012). Untuk gaya tangensialnya dipakai batas Betz ($C_p = 16/27$) sebagai batas atas, sedangkan beban berat bilah dihitung pada posisi mendatar.

```math
\begin{aligned}
T &= \frac{1}{2}\rho U^{2} A C_T, \qquad \frac{dT}{dr} = \frac{2T\,r}{N_b\left(R^{2} - r_0^{2}\right)}, \\
M_a(r) &= \int_{r}^{R}\left(r' - r\right)\frac{dT}{dr'}\,dr'
\end{aligned}
\qquad \text{(11)}
```

```math
\begin{aligned}
\sigma &= \frac{F_c}{A_p} - \frac{\left(M_a I_{bb} - M_b I_{ab}\right)a + \left(M_b I_{aa} - M_a I_{ab}\right)b}{I_{aa} I_{bb} - I_{ab}^{2}}, \\
F_c(r) &= \int_{r}^{R} \rho_k A_p\,\omega^{2} r'\,dr', \qquad SF = \frac{\sigma_u}{\sigma_{\mathrm{maks}}}
\end{aligned}
\qquad \text{(12)}
```

di sini $a$ adalah arah sejajar sumbu rotor, $b$ arah gerak bilah, $A_p$ luas penampang, sedangkan $`I_{aa} = \int a^{2}\,dA`$, $`I_{bb} = \int b^{2}\,dA`$, dan $`I_{ab} = \int ab\,dA`$ dihitung terhadap titik berat penampang.

**Momen lentur.** Karena beban per satuan panjang berbentuk $q = k_q r$, integral momen pada Persamaan (11) bisa diselesaikan langsung secara analitik:

```math
M(r) = k_q\left[\frac{R^{3} - r^{3}}{3} - \frac{r\left(R^{2} - r^{2}\right)}{2}\right]
```

Momen tangensial $M_b$ dihitung memakai pola yang sama dari torsi Betz per bilah, lalu ditambah atau dikurangi momen akibat berat bilah. Sementara itu, gaya sentrifugal $F_c$ dan momen berat dijumlahkan elemen demi elemen untuk bagian bilah yang berada di luar titik tinjau.

**Sifat penampang.** Profil NACA dengan tebal hasil pengukuran disusun dari 400 titik keliling dengan jarak kosinus (sehingga titik-titiknya lebih rapat di bagian tepi depan dan tepi belakang), lalu diputar sebesar sudut tali busur masing-masing stasiun. Luas, titik berat, dan momen kedua luasnya dihitung menggunakan rumus poligon yang diturunkan dari teorema Green. Dengan mendefinisikan $s_i = a_i b_{i+1} - a_{i+1} b_i$:

```math
\begin{aligned}
A_p &= \frac{1}{2}\sum_i s_i, \qquad \bar{a} = \frac{\sum_i \left(a_i + a_{i+1}\right)s_i}{6A_p}, \\
I_{aa} &= \frac{1}{12}\sum_i \left(a_i^{2} + a_i a_{i+1} + a_{i+1}^{2}\right)s_i - A_p\,\bar{a}^{2}
\end{aligned}
```

Besaran $I_{bb}$ dan $I_{ab}$ dicari dengan bentuk penjumlahan yang serupa.

**Tegangan.** Persamaan (12) diturunkan dari kesetimbangan momen pada penampang bilah. Distribusi tegangan dimisalkan linear, yaitu $\sigma = F_c/A_p + c_1 a + c_2 b$, lalu konstanta $c_1$ dan $c_2$ dipilih supaya $`\int \sigma a\,dA = -M_a`$ dan $`\int \sigma b\,dA = -M_b`$. Perhitungan tegangan dilakukan di seluruh titik keliling pada tepi dalam tiap elemen untuk dua arah berat bilah, setelah itu diambil nilai mutlak terbesarnya.

**Elemen hingga.** Bilah dimodelkan sebagai balok Euler–Bernoulli yang terjepit di pangkal $r_0 = 0{,}225\text{ m}$ dan dipecah menjadi 90 elemen (10 elemen untuk tiap stasiun, panjang $L = 7{,}5\text{ mm}$) menggunakan fungsi bentuk Hermite kubik. Tiap simpul memiliki dua derajat kebebasan, yakni lendutan dan sudut kemiringan. Untuk beban terbagi linear $q_1 \to q_2$, matriks kekakuan, matriks massa konsisten, dan vektor gaya simpul setara pada setiap elemen ditulis sebagai berikut:

```math
\mathbf{k}_e = \frac{E I_{\min}}{L^{3}}
\begin{bmatrix}
12 & 6L & -12 & 6L \\
6L & 4L^{2} & -6L & 2L^{2} \\
-12 & -6L & 12 & -6L \\
6L & 2L^{2} & -6L & 4L^{2}
\end{bmatrix}
```

```math
\mathbf{m}_e = \frac{\rho_k A_p L}{420}
\begin{bmatrix}
156 & 22L & 54 & -13L \\
22L & 4L^{2} & 13L & -3L^{2} \\
54 & 13L & 156 & -22L \\
-13L & -3L^{2} & -22L & 4L^{2}
\end{bmatrix}
```

```math
\mathbf{f}_e = \frac{L}{60}
\begin{bmatrix}
21q_1 + 9q_2 \\
L\left(3q_1 + 2q_2\right) \\
9q_1 + 21q_2 \\
-L\left(2q_1 + 3q_2\right)
\end{bmatrix}
```

Nilai $I_{\min}$ diambil sebagai nilai eigen terkecil dari matriks momen inersia penampang (`numpy.linalg.eigvalsh`):

```math
\mathbf{I} = \begin{bmatrix} I_{aa} & I_{ab} \\ I_{ab} & I_{bb} \end{bmatrix}
```

Setelah seluruh elemen dirakit dan dua derajat kebebasan pada pangkal dibuat nol, lendutan ujung diperoleh dari penyelesaian sistem linear $\mathbf{K}\mathbf{u} = \mathbf{F}$ (`numpy.linalg.solve`), sedangkan frekuensi lentur pertama didapat dari masalah nilai eigen umum $\mathbf{K}\boldsymbol{\phi} = \omega^{2}\mathbf{M}\boldsymbol{\phi}$ (`scipy.linalg.eigh`) dengan $f_1 = \omega_1/(2\pi)$. Lendutan dihitung untuk dua skenario beban, yaitu gaya dorong ekstrem dan beban uji 1,2 kg di ujung bilah sebagaimana uji lendutan bilah SB-7 pada Hosman (2012).

**$J$ bilah terkecil.** Bilah teroptimasi dimisalkan tetap mempunyai bentuk luar yang sama, tetapi memakai bahan pejal dengan massa jenis $k$ kali kayu serta kekuatan spesifik dan kekakuan spesifik yang tetap ($\sigma_u = k \times 89\text{ MPa}$ dan $E = k \times 13.500\text{ MPa}$). Nilai $k$ terkecil dicari sebagai akar persamaan $SF(k) - 2 = 0$ lewat metode Brent (`scipy.optimize.brentq`, gabungan metode bagi dua, secant, dan interpolasi kuadrat balik) pada rentang 0,05–1 dengan toleransi $10^{-10}$. Sesudah itu dua syarat kekakuan dicek, yaitu $f_1$ tidak boleh turun di bawah frekuensi 3P dan lendutan beban uji tidak melebihi 40 mm. Karena $f_1 \propto \sqrt{E}$ dan lendutan berbanding terbalik dengan $E$, modulus elastisitas minimum bisa langsung dihitung dari hasil pada nilai $k$ tersebut.

**Hasil:** Untuk bilah acuan, $\sigma_{\mathrm{maks}} = 8{,}69\text{ MPa}$ terjadi di $r = 0{,}45\text{ m}$ dengan $SF = 10{,}24$. Batas $SF = 2$ tercapai saat $k = 0{,}200$, sehingga $J$ bilah terkecil menjadi $0{,}045\text{ kg}\cdot\text{m}^2$ (setara massa jenis 108 kg/m³ dan $\sigma_u = 17{,}80\text{ MPa}$). Menariknya, tegangan maksimum sedikit naik menjadi 8,90 MPa di $r = 0{,}525\text{ m}$ karena tarikan sentrifugal yang sebelumnya ikut mengurangi tegangan tekan juga ikut mengecil. Frekuensi $f_1$ tetap berada di 50,85 Hz (di atas $3\text{P} = 46{,}69\text{ Hz}$) dan lendutan beban uji tercatat 28,71 mm, sehingga pembatas utama $J$ adalah faktor kekuatan. Dari syarat kekakuan, modulus elastisitas minimum yang dibutuhkan adalah 2.276 MPa.

### 5. Perbandingan respons dan kepekaan terhadap $J_0$ (`respons_poros.py`)

```math
\frac{t_{s,\mathrm{acuan}} - t_{s,\mathrm{opt}}}{t_{s,\mathrm{acuan}}} = \frac{J_{\mathrm{acuan}} - J_{\mathrm{opt}}}{J_{\mathrm{acuan}} + J_0} \qquad \text{(13)}
```

```math
E_k = \frac{1}{2} J \omega^{2} \qquad \text{(14)}
```

Besaran $J_0$ mencakup inersia hub, kedua piringan generator, dan blok pangkal bilah yang tidak ikut berubah saat bilahnya diganti. Meskipun selisih mutlak waktu penetapan tidak terpengaruh oleh $J_0$, persentase penurunannya akan mengecil ketika $J_0$ semakin besar. Di dalam kode, nilai ini dihitung langsung dari Persamaan (13) untuk $J_0 = 0$; $0{,}1$; dan $0{,}2\text{ kg}\cdot\text{m}^2$.

**Hasil:** Kedua rotor menghasilkan $K_m = 22{,}10\text{ (rad/s)/(N}\cdot\text{m)}$ dan $G(0) = 9{,}79\text{ V/(N}\cdot\text{m)}$. Nilai $\tau_m$ turun dari 5,02 s menjadi 1,00 s, sedangkan $`t_{s,2\%}`$ turun dari 19,65 s menjadi 3,93 s (berkurang 80,0%). Jika memperhitungkan $J_0 = 0{,}1$ dan $0{,}2\text{ kg}\cdot\text{m}^2$, penurunannya berubah menjadi 55,6% dan 42,6%. Energi kinetik rotor saat putaran tunak juga turun dari 75,38 J menjadi 15,08 J.

### 6. Model taklinear dan hembusan angin (`hembusan.py`)

```math
\begin{aligned}
J\,\frac{d\omega}{dt} &= \tau_a - \left(c_r + c_{e0}\right)\omega, \\
\tau_a &= \frac{1}{2}\rho A R\,v^{2}\,\frac{C_p(\lambda)}{\lambda} + c_r\,\omega, \qquad \lambda = \frac{\omega R}{v}
\end{aligned}
\qquad \text{(15)}
```

```math
\tau_{\mathrm{ef}} = \frac{J}{c_r + c_{e0} + c_a}, \qquad c_a = -\frac{\partial \tau_a}{\partial \omega}
```

```math
v(t) = v_0 + \frac{\Delta v}{2}\left[1 - \cos\frac{2\pi\left(t - t_0\right)}{T_h}\right], \qquad t_0 \le t \le t_0 + T_h \qquad \text{(16)}
```

Model fungsi alih di bagian 3 masih menganggap torsi angin tetap. Ketika kecepatan angin berubah-ubah, torsi angin ikut bergantung pada $\lambda$, sehingga persamaan geraknya menjadi taklinear seperti ditunjukkan pada Persamaan (15). Tahapan perhitungannya berjalan sebagai berikut:

- **Kurva $C_p\text{--}\lambda$.** Data 34 titik hasil digitasi kurva terukur Hosman (2012) pada selang $\lambda$ = 5,10–8,40 didekati dengan polinomial derajat tiga menggunakan metode kuadrat terkecil (`numpy.polyfit`).
- **Putaran seimbang.** Akar persamaan $`\tau_a(v, \omega) - (c_r + c_{e0})\,\omega = 0`$ dicari memakai metode Brent (`brentq`) di dalam rentang $\lambda$ kurva tersebut.
- **Kemiringan torsi.** Nilai $c_a$ dihitung memakai turunan numerik beda tengah:

```math
c_a \approx -\frac{\tau_a(\omega + h) - \tau_a(\omega - h)}{2h}, \qquad h = 10^{-4}\,\omega
```

- **Persamaan gerak.** Persamaan (15) diintegralkan memakai metode Runge–Kutta orde 4(5) berlangkah adaptif (Dormand–Prince, metode bawaan `scipy.integrate.solve_ivp`) dengan toleransi relatif dan absolut $10^{-9}$, langkah waktu maksimum 0,01 s, lalu hasilnya dicatat setiap 5 ms selama 20 s. Profil hembusan pada Persamaan (16) menggunakan $v_0 = 4{,}14\text{ m/s}$, $\Delta v = 0{,}5\text{ m/s}$, $t_0 = 2\text{ s}$, dan $T_h = 6\text{ s}$.
- **Keadaan kuasi-tunak ($J \to 0$).** Pada batas ini poros dianggap langsung mengikuti putaran seimbangnya di setiap saat, sehingga putaran seimbang dihitung ulang pada kecepatan angin di masing-masing titik waktu.
- **Daya dan energi.** Daya pada beban dihitung dengan $P = (K_e\omega)^{2}R_b/(R_a + R_b)^{2}$, lalu total energinya $`\int P\,dt`$ dihitung menggunakan aturan trapesium (`scipy.integrate.trapezoid`).

**Hasil:** Putaran seimbang pada angin 4,14 m/s tercatat 25,81 rad/s ($\lambda = 5{,}61$), hampir berimpit dengan hasil model linear. Konstanta waktu efektifnya adalah $\tau_{\mathrm{ef}} = 2{,}45\text{ s}$ pada rotor acuan dan 0,49 s pada rotor teroptimasi. Puncak daya beban mengalami keterlambatan 1,27 s dan 0,39 s terhadap puncak daya kuasi-tunak, sedangkan total energi selama 20 s relatif sama, yakni 588,3 J, 589,6 J, serta 589,8 J untuk kondisi kuasi-tunak.

### 7. Identifikasi $J$ (`identifikasi.py`)

```math
J = \tau_{\mathrm{ukur}}\left(c_r + c_{e1} + c_a\right), \qquad c_{e1} = \frac{K_t K_e}{R_a + R_{b1}} \qquad \text{(17)}
```

Saat angin dijaga tetap, hambatan beban dinaikkan secara langkah dari 4,68 Ω ke $R_{b1} = 5{,}3$ Ω. Kenaikan hambatan ini menurunkan arus, sehingga torsi lawan dari generator ikut mengecil dan putaran poros naik menuju titik kerja baru. Respons peralihannya disimulasikan memakai model taklinear (Runge–Kutta orde 4(5) dengan toleransi $10^{-10}$) lalu dicuplik pada frekuensi 50 Hz selama 15 s sebagai pengganti data pengukuran. Dari data putaran tersebut, nilai $J$ diperkirakan kembali lewat dua cara:

1. **Cara pertama.** Data dicocokkan dengan kurva eksponensial $`\omega(t) = \omega_\infty - (\omega_\infty - \omega_0)\,e^{-t/\tau}`$ melalui kuadrat terkecil taklinear (Levenberg–Marquardt, `scipy.optimize.curve_fit`) untuk memperoleh $\tau$, lalu $J$ dihitung memakai Persamaan (17) dengan $c_a$ yang dicari lewat beda tengah pada putaran akhir.
2. **Cara kedua.** Nilai $J$ dicari langsung dengan meminimumkan $`\sum_n \left[\omega_{\mathrm{model}}(t_n; J) - \omega_n\right]^{2}`$. Setiap nilai $J$ yang diuji membutuhkan satu kali penyelesaian persamaan gerak, dan pencariannya memakai metode Brent berbatas (`scipy.optimize.minimize_scalar` dengan `method="bounded"`) pada selang 0,5 sampai 2 kali hasil cara pertama, dengan toleransi $10^{-9}\text{ kg}\cdot\text{m}^2$.

**Hasil:** Cara pertama menghasilkan $J = 0{,}237$ dan $0{,}047\text{ kg}\cdot\text{m}^2$, atau sekitar 4,4% dan 3,9% lebih tinggi daripada nilai $J$ sebenarnya karena torsi angin tidak berubah secara linear terhadap putaran saat titik kerjanya bergeser. Cara kedua memang mengembalikan nilai $J$ secara tepat, tetapi hasil ini baru membuktikan bahwa prosedurnya tidak bias, sebab data ujinya berasal dari model yang sama dan belum disertai derau. Pengaruh derau sensor maupun ketidakpastian kurva $C_p$ belum dimasukkan pada simulasi ini.

### Pilihan metode numerik

| Komponen | Pendekatan | Modul |
| :--- | :--- | :--- |
| $J$ bilah | penjumlahan diskret aturan titik tengah, 9 elemen | `geometri_bilah.py` |
| Koefisien luas NACA | integral analitik | `geometri_bilah.py` |
| Tebal relatif | interpolasi linear (`numpy.interp`) | `geometri_bilah.py` |
| Sifat penampang | rumus poligon (teorema Green), 400 titik berjarak kosinus; $I_{\min}$ dengan `numpy.linalg.eigvalsh` | `struktur_bilah.py` |
| Tegangan | lentur takseimbang, integral momen beban secara analitik | `struktur_bilah.py` |
| Lendutan dan $f_1$ | elemen hingga Euler–Bernoulli, 90 elemen Hermite kubik; `numpy.linalg.solve` dan `scipy.linalg.eigh` | `struktur_bilah.py` |
| $k$ terkecil | metode Brent (`brentq`), toleransi $10^{-10}$ | `struktur_bilah.py` |
| Respons langkah | `scipy.signal.step`, 25.001 titik; interpolasi linear untuk $\tau_m$ dan $`t_{s,2\%}`$ | `respons_poros.py` |
| Kurva $C_p\text{--}\lambda$ | polinomial derajat 3, kuadrat terkecil (`numpy.polyfit`) | `hembusan.py` |
| Putaran seimbang | metode Brent (`brentq`) | `hembusan.py` |
| $c_a$ | beda tengah, $`h = 10^{-4}\,\omega`$ | `hembusan.py` |
| Persamaan gerak taklinear | Runge–Kutta 4(5) Dormand–Prince (`solve_ivp`), toleransi $10^{-9}$ | `hembusan.py` |
| Energi | aturan trapesium (`trapezoid`) | `hembusan.py` |
| Identifikasi cara pertama | Levenberg–Marquardt (`curve_fit`) | `identifikasi.py` |
| Identifikasi cara kedua | Runge–Kutta 4(5) (toleransi $10^{-10}$) dan Brent berbatas (`minimize_scalar`) | `identifikasi.py` |

## Pengujian dan validasi

Repositori ini tidak menyediakan folder pengujian tersendiri. Sebagai gantinya, pemeriksaan konsistensi disisipkan langsung di dalam perhitungan dan ikut dicetak ketika `main.py` dijalankan:

- Respons langkah dari `signal.step` dicocokkan dengan solusi analitik Persamaan (8), dengan selisih terbesar $`1{,}4 \times 10^{-11}\%`$ terhadap putaran akhir.
- Nilai $\tau_m$ dan $`t_{s,2\%}`$ yang dibaca dari kurva cocok dengan hasil Persamaan (7) dan (9) hingga empat angka di belakang koma.
- Luas penampang stasiun pertama dari pendekatan $`k\,(t/c)\,c^{2}`$ sebesar 1.921,9 mm², hampir sama dengan hasil poligon 400 titik sebesar 1.921,8 mm².
- Galat terbesar polinomial $C_p$ terhadap 34 titik data digitasi adalah 0,00011.
- Nilai $\lambda$ sepanjang simulasi hembusan selalu diperiksa agar tidak keluar dari rentang data kurva $C_p$ (5,10–8,40); jika keluar, program langsung berhenti dengan `RuntimeError`.
- Pada uji identifikasi, cara kedua mengembalikan $J$ model dengan galat 0,00000% (pada lima angka desimal yang ditampilkan), yang menandakan solver persamaan gerak dan pencarian $J$ sudah konsisten.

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
| :--- | :---: | :---: |
| $J_{\mathrm{bilah}}$ (kg·m²) | 0,227 | 0,045 |
| Massa bagian berprofil per bilah (g) | 326 | 65 |
| Tegangan terbesar $\sigma_{\mathrm{maks}}$ (MPa) | 8,69 | 8,90 |
| Faktor keamanan $SF$ | 10,24 | 2,00 |
| Frekuensi lentur pertama $f_1$ (Hz) | 50,85 | 50,85 |
| Konstanta waktu poros $\tau_m$ (s) | 5,02 | 1,00 |
| Waktu penetapan 2% (s) | 19,65 | 3,93 |
| Faktor konversi torsi → putaran ((rad/s)/(N·m)) | 22,10 | 22,10 |
| Tunda puncak daya saat hembusan (s) | 1,27 | 0,39 |

Seluruh angka di atas berasal dari simulasi model pada angin 4,14 m/s dan belum diverifikasi lewat pengujian perangkat fisik. Bilah teroptimasi juga masih berupa syarat sifat mekanik bahan, belum merujuk pada satu jenis material komersial tertentu.

## Berkas model 3D

Folder `cad/stl` menyimpan model turbin dalam format STL biner bersatuan milimeter pada posisi terakit. Orientasi sumbunya adalah sumbu X searah sumbu rotor dan menghadap arah datang angin, sumbu Y ke samping, serta sumbu Z ke atas. Titik nol diletakkan di sumbu menara tepat di permukaan tanah, dengan sumbu rotor berada di ketinggian 1.600 mm.

- `rakitan_turbin.stl` memuat gabungan seluruh komponen turbin dalam satu berkas.
- Berkas-berkas lainnya berisi komponen terpisah per jenis bagian, contohnya `bilah.stl` (tiga bilah), `stator.stl`, `kumparan.stl` (enam kumparan), dan `menara.stl`.

Semua berkas sudah diperiksa dalam keadaan tertutup (tanpa tepi terbuka) dan manifold, sehingga bisa langsung dibuka di perangkat lunak CAD atau slicer. Ada dua catatan yang perlu diingat:

- Penampang bilah pada model CAD menggunakan profil rancangan NACA 4415 dan 4412, sedangkan momen inersia bilah di dalam simulasi dihitung dari tebal hasil pengukuran yang lebih tebal, sehingga volume `bilah.stl` tidak dipakai untuk menghitung $J$.
- Dimensi blok pangkal bilah, hub, generator, ekor, dan menara tidak dicantumkan secara rinci di sumber acuan, sehingga bentuk komponen-komponen tersebut dibuat sederhana sebagai ilustrasi rakitan.

## Referensi

1. N. Hosman, *Performance analysis and improvement of a small locally produced wind turbine for developing countries*, Master of Science Thesis, Faculty of Aerospace Engineering, Delft University of Technology, 2012. Data geometri dan tebal bilah, kurva $C_p\text{--}\lambda$ dan $C_T\text{--}\lambda$, parameter generator, serta susunan hub diambil dari sumber ini.
2. Forest Products Laboratory, *Wood Handbook: Wood as an Engineering Material*, General Technical Report FPL-GTR-190, USDA Forest Service, 2010. Acuan massa jenis kayu Douglas-fir.
3. R. P. Brent, *Algorithms for Minimization without Derivatives*, Prentice-Hall, 1973.
4. J. R. Dormand dan P. J. Prince, "A family of embedded Runge-Kutta formulae", *Journal of Computational and Applied Mathematics*, vol. 6, no. 1, 1980.
5. P. Virtanen dkk., "SciPy 1.0: fundamental algorithms for scientific computing in Python", *Nature Methods*, vol. 17, 2020.

## Kontak

Sandy Fauzi Amrulloh (sandy24001@mail.unpad.ac.id)

## Lisensi

- Kode pada `main.py` dan `src/` menggunakan lisensi MIT (rincian ada di berkas `LICENSE`).
- Model 3D beserta gambar tampak di folder `cad/` menggunakan lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.id), sehingga boleh digunakan maupun dimodifikasi dengan mencantumkan sumbernya.

Ketentuan lisensi di atas hanya berlaku untuk karya kelompok ini. Data geometri bilah, kurva $C_p\text{--}\lambda$, dan data generator tetap milik sumber aslinya (Hosman, 2012) sehingga tetap perlu dirujuk ke sumber tersebut.
