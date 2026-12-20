# Peramalan Curah Hujan Harian Kota Semarang dengan Regresi Linear Berganda dan Backtest Waktu

Repositori ini membangun dan mengevaluasi model regresi linear berganda untuk
meramal curah hujan harian (RR, mm) di Kota Semarang. Model dibandingkan dengan
versi awal (delapan prediktor saat ini) dan versi penyempurnaan (lima prediktor
saat ini ditambah lag satu hari), serta dengan pembanding klaim berupa
prediksi rata-rata historis (naive/climatology).

Seluruh proses — pemuatan data, pembersihan, pembentukan fitur, backtest,
metrik, dan visualisasi — ada pada paket `weather_semarang`. Notebook bersih
memakai paket yang sama, sehingga tidak ada dua implementasi yang berjalan
terpisah.

---

## 1. Deskripsi Proyek

Tujuan operasional proyek ini adalah:

1. Memadatkan data cuaca harian 2017–2024 menjadi himpunan pasangan
   (fitur hari ini, curah hujan hari berikutnya).
2. Melatih dan mengevaluasi regresi linear dengan backtest jendela
   memperluas tanpa shuffling.
3. Membandingkan tiga skenario: model awal, model penyempurnaan, dan
   pembanding naive.
4. Melaporkan metrik secara jujur, termasuk bias rata-rata dan varians
   antarfold, bukan hanya satu angka akurasi.

Proyek ini bukan sistem peringatan banjir yang terkalibrasi. Analisis
potensi banjir di sini adalah heuristik yang diwarisi dari notebook asli,
dengan catatan eksplisit bahwa ambangnya tidak divalidasi terhadap data
kejadian banjir.

---

## 2. Latar Belakang Penelitian

Curah hujan harian memiliki distribusi yang sangat tidak simetri: banyak
hari tidak hujan, sementara beberapa hari terjadi curah hujan ekstrem.
Regresi linear biasa meramal rata-rata bersyarat, sehingga bisa berada di
sisi yang terlalu rendah pada kejadian ekstrem. Persoalan ini menjadi
alasan proyek mencantumkan pembanding naive dan menganalisis bias serta
residual, bukan hanya RMSE.

Kota Semarang memiliki pola curah hujan yang dipengaruhi suhu, kelembapan,
dan angin. Data BMKG-style dengan kolom temperatur, kelembapan, curah hujan,
lama penyinaran, dan kecepatan arah angin tersedia dalam notebook asli.
Notebook asli menggunakan regresi linear berganda dan backtest berkala,
namun masih memiliki beberapa masalah metodologis: rumus MAPE yang bukan
MAPE standar, evaluasi akhir yang memakai variabel lama, pengisian nilai
rata-rata seluruh data, dan perbandingan model pada himpunan uji yang
tidak sepenuhnya sejajar. Repositori ini memperbaiki hal-hal tersebut
sementara mempertahankan tujuan analisis.

---

## 3. Rumusan Masalah

1. Bagaimana meramal curah hujan harian di Kota Semarang menggunakan
   variabel cuaca hari ini dan lag satu hari?
2. Apakah penambahan lag dan penghapusan variabel yang kurang berkorelasi
   memperbaiki kinerja out-of-sample dibanding model awal?
3. Seberapa besar perbaikan dibanding pembanding naive, dan apa trade-off
   nya dalam bentuk bias, varians antarfold, dan keterbatasan pada
   curah hujan ekstrem?

---

## 4. Tujuan Penelitian

- Mengimplementasikan pipeline reproduktif dari data mentah hingga metrik.
- Menguji dua set fitur dengan protokol backtest yang sama.
- Menyediakan pembanding naive untuk menilai manfaat nyata fitur cuaca.
- Dokumentasikan asumsi, metrik, dan keterbatasan secara transparan.

---

## 5. Dataset dan Sumber Data

- **Berkas:** `data/raw/weather_semarang.csv`.
- **Jumlah:** 2.677 baris harian, 1 Januari 2017–30 April 2024.
- **Kolom:** `Tn`, `Tx`, `Tavg`, `RH_avg`, `RR`, `ss`, `ff_x`, `ddd_x`,
  `ff_avg`, `ddd_car`.
- **Satuan:** temperatur °C, kelembapan %, curah hujan mm, penyinaran jam,
  kecepatan angin m/s, arah angin°.
- **Kode sentinel:** 8888 = data tidak terukur, 9999 = tidak ada data.
- **Sumber:** unggahan Google Drive yang dirujuk notebook asli
  (`id=1NJhxNWsu4p1plfdgZEDzQJjgSqMk-aQ3`), diakses 21 Desember 2026.
- **Lisensi:** lisensi eksplisit tidak tercantum pada berkas unduhan.
  Pengguna perlu memverifikasi kelayakan lisensi sebelum distribusi ulang.
  Data disertakan karena berukuran kecil (130 KB) dan diperlukan untuk
  reproduksi.

`data/README.md` memuat penafsiran kolom dan catatan pembersihan.

---

## 6. Metodologi

### 6.1 Pembersihan data

1. Membaca CSV dengan `Tanggal` sebagai indeks dan memastikan tipe datetime.
2. Mengganti 8888 dan 9999 menjadi NaN.
3. Membuang `ddd_car` karena tidak dipakai model.
4. Membangun target sebagai `RR` hari berikutnya.
5. Membuang baris dengan nilai hilang pada prediktor atau target.

Tidak ada imputasi. Ini disengaja: imputasi dengan nilai rata-rata seluruh
data dapat membawa informasi dari masa depan atau menutupi pola hilang.
Jumlah baris yang dibuang kecil dan tercermin pada jumlah sampel uji.

### 6.2 Set fitur

- **Baseline:** delapan variabel saat ini — `Tn`, `Tx`, `Tavg`, `RH_avg`,
  `RR`, `ff_x`, `ddd_x`, `ff_avg`.
- **Improved:** lima variabel saat ini — `Tx`, `Tavg`, `RH_avg`, `RR`,
  `ddd_x` — ditambah lag satu hari masing-masing, total sepuluh prediktor.
- **Naive:** prediksi rata-rata curah hujan pada periode latih.

Seluruh set fitur dibangun dari satu himpunan baris bersama, sehingga
baseline dan improved diuji pada tanggal yang identik. Ini memperbaiki
kelemahan notebook asli yang dapat menjadikan perbandingan tidak sebanding.

### 6.3 Model

- Regresi linear biasa (`LinearRegression`) untuk baseline dan improved.
- Ridge regression tersedia melalui `--model ridge` dengan alpha tetap 1,0.
- DummyRegressor dengan strategi rata-rata untuk pembanding naive.

Model linear diuji pada data mentah, bukan data terstandardisasi. Rumus
koefisien yang ditulis langsung dapat digunakan dengan satuan asli.

### 6.4 Backtest

Protokol jendela memperluas:

- Pelatihan awal: 2.190 baris (sekitar 6 tahun).
- Setiap putaran uji: 90 baris, hingga data habis.
- Model dilatih ulang pada seluruh data sebelum blok uji.
- Tidak ada shuffling dan tidak ada pelatihan pada data uji.

Ini meniru penggunaan aktual: model hanya boleh melihat data historis.
Terakhir ada satu blok uji pendek (12 hari) karena sisa data.

### 6.5 Metrik

Untuk aktual $y_i$ dan prediksi $\hat{y}_i$:

- RMSE: $\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}$
- MAE: $\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat{y}_i|$
- TAE: $\sum_{i=1}^{n}|y_i-\hat{y}_i|$
- R²: $1-\frac{\sum (y_i-\hat{y}_i)^2}{\sum (y_i-\bar{y})^2}$
- MAPE standar: $\frac{100\%}{n}\sum_{i=1}^{n}\left|\frac{y_i-\hat{y}_i}{y_i}\right|$
  dengan nilai akual nol diabaikan.
- MAPE bias rata-rata (rumus notebook asli):
  $\left|\frac{\bar{y}-\overline{\hat{y}}}{\bar{y}}\right|\times 100\%$.

Dua versi MAPE dilaporkan karena keduanya menjawab pertanyaan yang
berbeda. MAPE standar sangat peka terhadap nilai nol dan kecil pada data
curah hujan; MAPE bias rata-rata mengukur kecenderungan over/underprediction
secara agregat.

---

## 7. Landasan Matematis

Model linear:

$$
\hat{y}_i = \beta_0 + \sum_{j=1}^{p}\beta_j x_{ij}.
$$

Estimator ordinary least squares memilih $\beta$ yang meminimalkan
$\sum_{i=1}^{n}(y_i-\hat{y}_i)^2$. Dengan desain $X$ dan vektor $y$,
solusi normalnya adalah $\hat{\beta}=(X^\top X)^{-1}X^\top y$ bila $X^\top X$
terbatasi. Implementasi memakai SVD yang stabil, bukan invers matriks
eksplisit.

Backtest jendela memperluas memakai urutan pelatihan
$\{(X_{1:t}, y_{1:t})\}$ untuk uji $(X_{t+1:t+h}, y_{t+1:t+h})$, dengan
$t$ bertambah langkah $h$. Metrik dihitung pada gabungan semua blok uji
dan juga per blok untuk melihat stabilitas.

Untuk pembanding naive, $\hat{y}_i=\bar{y}_{\text{latih}}$ sehingga
R²-nya mendekati nol atau negatif pada set uji, dan RMSE-nya menjadi
basis sederhana untuk menilai manfaat fitur.

---

## 8. Struktur Direktori

```text
peramalan-cuaca-kota-semarang/
├── README.md
├── LICENSE
├── CITATION.cff
├── pyproject.toml
├── requirements.txt
├── data/
│   ├── raw/weather_semarang.csv
│   └── README.md
├── notebooks/
│   ├── original/Peramalan_Cuaca_Kota_Semarang_asis.ipynb
│   └── cleaned/01_peramalan_cuaca_semarang.ipynb
├── src/weather_semarang/
│   ├── __init__.py
│   ├── config.py
│   ├── data.py
│   ├── preprocessing.py
│   ├── models.py
│   ├── evaluation.py
│   ├── visualization.py
│   └── pipeline.py
├── scripts/run_experiment.py
├── tests/
├── results/
│   ├── figures/
│   └── tables/
├── docs/
│   ├── metodologi.md
│   └── laporan-ilmiah.md
└── publications/medium-article.md
```

---

## 9. Instalasi

Prasyarat: Python 3.10+.

```bash
cd peramalan-cuaca-kota-semarang
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Pada Windows, aktivasinya `.venv\Scripts\activate`.

---

## 10. Cara Menjalankan

Eksperimen lengkap:

```bash
python scripts/run_experiment.py \
  --data data/raw/weather_semarang.csv \
  --output results
```

Hasil ditulis ke `results/tables/` dan `results/figures/`.

Uji:

```bash
pytest -q
```

Contoh pemanggilan paket secara langsung:

```python
from weather_semarang.pipeline import run_experiment

result = run_experiment("data/raw/weather_semarang.csv", "results")
print(result["summary"])
```

---

## 11. Hasil Eksperimen

Backtest dengan n=462 tanggal uji yang sama untuk ketiga skenario.
Angka di bawah hasil eksekusi ulang, bukan output cache notebook asli.

| Set fitur | n | RMSE (mm) | MAE (mm) | R² | MAPE standar (%) | MAPE bias rata-rata (%) |
|---|---:|---:|---:|---:|---:|---:|
| Baseline (8 prediktor) | 462 | 15.374 | 7.031 | 0.1188 | 267.78 | 34.74 |
| Improved (10 prediktor) | 462 | 14.930 | 7.001 | 0.1690 | 273.24 | 28.05 |
| Naive (rata-rata latih) | 462 | 16.401 | 9.425 | -0.0028 | 445.53 | 5.44 |

Perbaikan improved dibaseline: RMSE -2.9%, MAE -0.4%, R² +0.050.
Perbaikan improved dibanding naive: RMSE -9.0%, MAE -25.7%, R² +0.172.

Catatan metrik:

- MAPE standar sangat besar karena 54,5% tanggal uji beraktual nol dan
  sebagian nilai aktual kecil. MAPE standar tidak metrik utama untuk data
  ini.
- Improved memiliki rata-rata prediksi 5,01 mm dibanding rata-rata aktual
  6,96 mm, sehingga underprediction agregat sekitar -1,95 mm.
- Curah hujan aktual maksimum pada uji 203,2 mm, sedangkan prediksi
  maksimum 35,73 mm. Model meramal nilai tipikal dengan lebih baik daripada
  kejadian ekstrem.
- Metrik per fold sangat bervariasi: RMSE berkisar 3,64–25,21 mm dan R²
  dari -0,205 sampai 0,149 pada set improved. Satu angka agregat tidak
  menggambarkan stabilitas.

Rumus improved (data mentah, 5 digit signifikan):

```text
Y = -18.02 + 0.2744 Tx - 2.0561 Tavg + 0.45092 RH_avg + 0.10943 RR
    + 0.0010354 ddd_x - 0.16117 Tx_lag1 + 1.6211 Tavg_lag1
    - 0.054585 RH_avg_lag1 + 0.1391 RR_lag1 + 0.0012048 ddd_x_lag1
```

Koefisien negatif pada `Tavg`, `RH_avg_lag1`, dan `Tx_lag1` menunjukkan
efek terkendali setelah variabel lain dimasukkan; interpretasi langsung
per variabel hati-hati karena korelasi antarfitur tetap ada.

Analisis banjir heuristik: prediksi maksimum 35,73 mm terhadap ambang
46 mm menghasilkan 77,66% dan label "berpotensi banjir". Ini hasil
heuristik, bukan kalibrasi resmi.

---

## 12. Visualisasi

File di `results/figures/`:

- `01_curah_hujan.png` — deret waktu RR setelah sentinel dijadikan NaN.
- `02_korelasi.png` — heatmap korelasi delapan variabel.
- `03_prediksi_baseline.png`, `03_prediksi_improved.png`,
  `03_prediksi_naive.png` — aktual versus prediksi sepanjang backtest.
- `04_residu_baseline.png`, `04_residu_improved.png` — residual terhadap
  prediksi.
- `05_perbandingan_model.png` — perbandingan RMSE dan MAE.

Tabel di `results/tables/`:

- `metrik_summary.csv` — metrik keseluruhan setiap skenario.
- `metrik_fold_*.csv` — metrik per fold.
- `prediksi_backtest.csv` — hasil per tanggal per skenario.
- `rumus_model.txt` — persamaan koefisien.
- `analisis_banjir.txt` — hasil heuristik banjir dan catatannya.

---

## 13. Pembahasan

Model improved sedikit lebih baik daripada baseline pada RMSE dan R², tetapi
perbaikan MAE hampir nol. Penambahan lag membantu sebagian variasi, tetapi
tidak mengubah sifat data yang sulit: mayoritas hari tidak hujan dan
curah hujan ekstrem tetap sulit diprediksi. Pembanding naive menunjukkan
bahwa regresi memberi manfaat nyata pada RMSE dan MAE, meski R² naive
mendekati nol.

Temuan paling penting bukan angka RMSE, melainkan pola galat: model
underprediction agregat dan memotong prediksi ekstrem. Ini konsisten dengan
sifat regresi linear pada distribusi yang benar-benar menebal ke kanan.
Untuk aplikasi perencanaan banjir, metrik yang lebih relevan meliputi
akurasi pada cuaca ekstrem, precision/recall ambang, dan skor koransi;
ketiganya tidak diuji di sini karena tidak ada dataset kejadian banjir.

Perbedaan dengan notebook asli berasal dari perbaikan metodologis, bukan
penambahan fitur. Notebook asli melaporkan RMSE 15,74 mm dan MAE 7,36 mm
pada model penyempurnaan; versi bersih melaporkan 14,93 mm dan 7,00 mm
dengan protokol uji yang sebanding. Perbedaan ini juga dipengaruhi
penghapusan imputasi 39,6 dan penyesuaian himpunan uji.

---

## 14. Keterbatasan

- Satu lokasi dan satu periode data; hasil tidak otomatis transfer ke kota
  lain atau periode lain.
- Regresi linear tidak menangkap non-linearitas, interaksi, dan struktur
  musiman secara eksplisit. Fitur musiman (sinusoid/kalender) belum
  ditambahkan.
- Tidak ada validasi silang berlapis atau interval kepercayaan.
- Dataset hanya satu kota; tidak ada data angin yang lebih rinci atau
  variabel topografi.
- MAPE tidak tepat untuk data dengan banyak nol; metrik tambahan seperti
  MASE atau skor koransi direkomendasikan.
- Analisis banjir berbasis ambang 46 mm yang tidak divalidasi.
- Tidak ada uji signifikansi koefisien atau diagnostik residual yang
  sistematis (Ljung–Box, heteroskedastisitas).

---

## 15. Pengembangan Selanjutnya

1. Menambahkan fitur musiman dan lag lag-7/lag-30.
2. Membandingkan dengan model Huber, Poisson/Tweedie, atau dua bagian
   (hurdle) untuk zero-inflation.
3. Menambahkan validasi silang berjendela dan interval kepercayaan.
4. Membangun metrik khusus cuaca ekstrem dan analsis cost-loss.
5. Menkalibrasi ambang banjir dengan data kejadian dan biaya kerugian.

---

## 16. Referensi

- Box, G. E. P., Jenkins, G. M., Reinsel, G. C., & Ljung, G. M. (2015).
  *Time Series Analysis: Forecasting and Control* (5th ed.). Wiley.
- Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The Elements of
  Statistical Learning* (2nd ed.). Springer.
- James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An
  Introduction to Statistical Learning* (2nd ed.). Springer.
- Scikit-learn developers. *Linear Regression*. Dokumentasi scikit-learn.
- Scikit-learn developers. *DummyRegressor*. Dokumentasi scikit-learn.
- statsmodels developers. *VAR models*. Dokumentasi statsmodels.
- Dataset curah hujan Kota Semarang. Unggahan Google Drive yang dirujuk
  notebook asli, diakses 21 Desember 2026.

---

## 17. Lisensi dan Sitasi

Lisensi: MIT (lihat `LICENSE`).

Jika digunakan dalam penelitian atau pengembangan, silakan sitasikan
repositori ini melalui `CITATION.cff`. Dataset tetap tunduk pada ketentuan
sumbernya.
