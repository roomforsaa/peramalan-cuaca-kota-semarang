# Peramalan Curah Hujan Harian Kota Semarang dengan Regresi Linear Berganda dan Backtest Waktu

**Abstrak**

Penelitian ini membangun dan mengevaluasi model regresi linear berganda untuk
meramal curah hujan harian (mm) di Kota Semarang menggunakan data 1 Januari
2017–30 April 2024. Tujuan adalah membandingkan model awal delapan prediktor,
model penyempurnaan lima prediktor saat ini ditambah lag satu hari, dan
pembanding rata-rata historis. Protokol yang dipakai adalah backtest jendela
memperluas tanpa shuffling, dengan pelatihan awal 2.190 baris dan blok uji 90
baris. Hasil menunjukkan model improved memiliki RMSE 14,93 mm, MAE 7,00 mm,
dan R² 0,169, lebih baik daripada baseline (RMSE 15,37 mm; R² 0,119) dan naive
(RMSE 16,40 mm; R² -0,003). Meski demikian, model mengunderprediction
agregat (rata-rata prediksi 5,01 mm dibanding aktual 6,96 mm) dan memotong
curah hujan ekstrem (prediksi maksimum 35,73 mm terhadap aktual 203,2 mm).
Metrik per fold bervariasi luas. Studi ini menyimpulkan bahwa regresi linear
memberi manfaat nyata dibanding klaim rata-rata, tetapi belum memadai untuk
cuaca ekstrem tanpa model non-linear atau dua bagian dan metrik khusus.

**Kata kunci:** curah hujan, regresi linear berganda, backtest, time series,
Kota Semarang.

---

## 1. Pendahuluan

Curah hujan harian memiliki distribusi yang tidak simetri: sebagian besar
hari tidak hujan, sedangkan beberapa hari mengalami curah hujan ekstrem.
Karakter ini membuat penilaian kinerja model tidak bisa hanya bergantung pada
rata-rata galat. Model yang cenderung mengunderprediction kejadian ekstrem
mungkin masih menunjukkan RMSE wajar jika sebagian besar hari adalah hari
kering.

Kota Semarang memiliki data cuaca harian yang mencakup temperatur, kelembapan,
curah hujan, penyinaran, dan angin. Notebook asli menggunakan regresi linear
berganda dan backtest berkala. Namun, ada beberapa kelemahan metodologis:
rumus yang disebut MAPE bukan MAPE standar, evaluasi akhir memakai variabel
lama, imputasi nilai rata-rata seluruh data, dan perbandingan model yang
belum pasti pada tanggal uji yang sama.

Penelitian ini bertanya: seberapa besar peningkatan kinerja out-of-sample
jika fitur diperbaiki dan protokol evaluasi dibuat sejajar? Apa trade-off
dalam bentuk bias, varians antarfold, dan performa pada curah hujan ekstrem?

Kontribusi penelitian ini adalah (a) pipeline reproduktif dari data mentah
hingga metrik, (b) perbandingan tiga skenario pada himpunan uji yang identik,
dan (c) dokumentasi jujur keterbatasan, termasuk bawah-prediksi ekstrem dan
ketergantungan pada ambang banjir yang tidak terkalibrasi.

## 2. Landasan Teori

Regresi linear berganda memodelkan rata-rata bersyarat target sebagai fungsi
linear fitur:

$$
\hat{y}_i=\beta_0+\sum_{j=1}^{p}\beta_j x_{ij}.
$$

Estimator ordinary least squares memilih koefisien yang meminimalkan
$\sum (y_i-\hat{y}_i)^2$. Solusinya adalah $\hat{\beta}=(X^\top X)^{-1}X^\top y$
bila matriks rancangan berpermatrokan; implementasi numerik memakai SVD yang
lebih stabil.

Backtest jendela memperluas meniru penggunaan aktual. Untuk blok uji
$t+1,\dots,t+h$, model dilatih pada $(X_{1:t},y_{1:t})$ lalu diprediksi.
Tidak ada data masa depan dalam pelatihan dan tidak ada shuffling.

Metrik RMSE, MAE, TAE, dan R² didefinisikan pada bagian metodologi. MAPE
standar peka terhadap nilai nol, sedangkan MAPE bias rata-rata mengukur
selisih rata-rata agregat. Keduanya tidak bersifat substitusi.

## 3. Metodologi

### 3.1 Data

Data berisi 2.677 baris harian (2017–2024) dengan sepuluh kolom. Sentinel
8888/9999 diubah menjadi NaN, `ddd_car` dibuang, dan target dibentuk sebagai
RR hari berikutnya. Satu himpunan baris bersama (2.652 baris) dipakai agar
baseline dan improved diuji pada tanggal yang sama; 25 baris (0,9%) dibuang
karena nilai hilang pada fitur, lag-fitur, atau target. Tidak ada imputasi.

### 3.2 Fitur dan model

Baseline memakai delapan fitur saat ini. Improved memakai `Tx`, `Tavg`,
`RH_avg`, `RR`, `ddd_x` serta lag satu hari masing-masing, total sepuluh
prediktor. Naive memakai rata-rata target periode latih. Model linear
dilatih dengan OLS; prediksi negatif dipotong ke nol.

### 3.3 Backtest dan evaluasi

Pelatihan awal 2.190 baris, blok uji 90 baris, model dilatih ulang pada
setiap blok. Terakhir ada blok 12 baris. Metrik dilaporkan per fold dan
gabungan. Analisis banjir memakai ambang 46 mm dari notebook asli sebagai
heuristik, bukan kalibrasi.

## 4. Hasil Penelitian

Tabel 1. Metrik backtest gabungan (n=462 tanggal uji untuk ketiga skenario).

| Set fitur | RMSE (mm) | MAE (mm) | R² | MAPE standar (%) | MAPE bias rata-rata (%) |
|---|---:|---:|---:|---:|---:|
| Baseline | 15.374 | 7.031 | 0.1188 | 267.78 | 34.74 |
| Improved | 14.930 | 7.001 | 0.1690 | 273.24 | 28.05 |
| Naive | 16.401 | 9.425 | -0.0028 | 445.53 | 5.44 |

Improved menurunkan RMSE 2,9% dan menaikkan R² 0,050 dibaseline; dibanding
naive, RMSE turun 9,0% dan MAE turun 25,7%. Namun, rata-rata prediksi improved
hanya 5,01 mm sementara rata-rata aktual 6,96 mm, sehingga bias agregat
-1,95 mm. Prediksi maksimum 35,73 mm jauh di bawah aktual maksimum 203,2 mm.
Artinya, model lebih baik pada kondisi tipikal tetapi melemahkan kejadian
ekstrem.

Tabel 2. Metrik per fold untuk set improved.

| Fold | Periode | n | RMSE | MAE | R² |
|---|---|---:|---:|---:|---:|
| 1 | 2023-01-24–2023-04-23 | 90 | 11.783 | 8.488 | 0.149 |
| 2 | 2023-04-24–2023-07-22 | 90 | 9.565 | 5.717 | 0.105 |
| 3 | 2023-07-23–2023-10-20 | 90 | 3.635 | 1.599 | -0.205 |
| 4 | 2023-10-21–2024-01-18 | 90 | 15.508 | 7.053 | 0.035 |
| 5 | 2024-01-19–2024-04-17 | 90 | 25.210 | 11.796 | 0.130 |
| 6 | 2024-04-18–2024-04-29 | 12 | 13.591 | 9.633 | -0.155 |

Keragaman ini menunjukkan bahwa satu angka agregat tidak mencerminkan
stabilitas. Fold 3 memiliki RMSE rendah tetapi R² negatif, yang berarti
kesalahan prediksi pada periode itu masih lebih besar daripada varians aktual
di sekitar rata-ratanya; fold 5 memiliki RMSE tinggi, kemungkinan karena kejadian
ekstrem.

## 5. Pembahasan

Perbaikan improved dibaseline modest pada RMSE dan MAE, tetapi R² naik lebih
terasa. Penambahan lag membantu sebagian variasi, sementara penghapusan `Tn`,
`ff_x`, dan `ff_avg` tidak otomatis meningkatkan kinerja. Perbandingan dengan
naive menunjukkan manfaat fitur cuaca, bukan sekadar efek rata-rata.

Temuan bawah-prediksi dan pemotongan ekstrem konsisten dengan sifat regresi
linear pada distribusi benar-benar menebal. Model meramal rata-rata bersyarat,
bukan maksimum. Untuk perencanaan banjir, metrik seperti akurasi pada ambang
ekstrem, precision/recall, dan skor cost-loss lebih relevan daripada RMSE
keseluruhan. Ketiga metrik itu tidak diuji karena tidak ada dataset kejadian
banjir.

MAPE standar sangat besar karena sebagian besar aktual nol atau kecil; itu
bukan bukti model buruk secara absolut, melainkan kegagalan metrik untuk
data zero-inflated. MAPE bias rata-rata menunjukkan improved lebih dekat
dibaseline pada kecenderungan agregat, tetapi naive bahkan lebih dekat pada
rata-rata karena ia hanya meniru rata-rata latih.

## 6. Keterbatasan dan Penelitian Selanjutnya

Keterbatasan: satu kota dan satu periode; regresi linear non-linear; tanpa
validasi silang berlapis atau interval kepercayaan; tanpa analisis residual
sistematis; tanpa data kejadian banjir; dan ambang banjir tidak terkalibrasi.

Langkah berikutnya: fitur musiman dan lag tambahan, model Huber/Tweedie atau
dua bagian (hurdle) untuk zero-inflation, validasi silang berjendela, metrik
khusus ekstrem, dan kalibrasi ambang dengan data kerugian/kejadian.

## 7. Kesimpulan

Regresi linear berganda dengan lag satu hari memperbaiki RMSE dan R² dibaseline
dan mengalahkan naive pada RMSE/MAE, tetapi perbaikan MAE dibaseline kecil.
Model tetap underprediction agregat dan tidak menangkap curah hujan ekstrem.
Oleh karena itu, model ini berguna untuk gambaran tipikal, bukan untuk
peringatan banjir ekstrem tanpa pengembangan lebih lanjut.

## Daftar Pustaka

- Box, G. E. P., Jenkins, G. M., Reinsel, G. C., & Ljung, G. M. (2015).
  *Time Series Analysis: Forecasting and Control* (5th ed.). Wiley.
- Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The Elements of
  Statistical Learning* (2nd ed.). Springer.
- James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An
  Introduction to Statistical Learning* (2nd ed.). Springer.
- Scikit-learn developers. *Linear Regression*. Dokumentasi scikit-learn.
- Scikit-learn developers. *DummyRegressor*. Dokumentasi scikit-learn.
- statsmodels developers. *VAR models*. Dokumentasi statsmodels.
