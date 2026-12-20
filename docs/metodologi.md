# Metodologi

## 1. Data dan Sumber

Data berupa cuaca harian Kota Semarang sejak 1 Januari 2017 sampai 30 April
2024 (2.677 baris). Kolom meliputi temperatur minimum/maksimum/rata-rata
(`Tn`, `Tx`, `Tavg`), kelembapan rata-rata (`RH_avg`), curah hujan (`RR`),
lama penyinaran (`ss`), kecepatan angin maksimum/rata-rata (`ff_x`,
`ff_avg`), arah angin saat kecepatan maksimum (`ddd_x`), dan arah angin
terbanyak (`ddd_car`).

Sumber adalah unggahan Google Drive yang dirujuk notebook asli. Kode
`8888` dan `9999` menandai data tidak terukur atau tidak ada data. Keduanya
diubah menjadi NaN. Kolom `ddd_car` dibuang karena tidak dipakai model.

## 2. Praprosesi

1. Membaca CSV dengan `Tanggal` sebagai indeks dan memastikan urutan waktu.
2. Mengganti sentinel 8888/9999 dengan NaN.
3. Membangun target `target_RR = RR.shift(-1)`, yaitu curah hujan hari
   berikutnya.
4. Menambah lag satu hari untuk setiap fitur dasar.
5. Membangun satu himpunan baris bersama: irisan baris yang lengkap untuk
   semua fitur dasar, lag-fitur, dan target.

Langkah 5 penting. Baseline memakai delapan fitur saat ini; improved memakai
lima fitur saat ini dan lima lag-fitur. Jika masing-masing dibangun sendiri,
himpunan tanggal uji dapat berbeda dan perbandingan kinerja tidak sebanding.
Dengan himpunan bersama, baseline dan improved diuji pada tanggal yang
identik.

Himpunan bersama menurunkan data dari 2.677 menjadi 2.652 baris (25 baris,
0,9%, dibuang). Penyebab utama adalah nilai hilang pada `RR` (8 termasuk
sentinel), `Tn` (4), dan baris setelah nilai hilang yang menjadikan lag-fitur
tidak lengkap, ditambah baris terakhir yang targetnya tidak ada.

Tidak dilakukan imputasi. Imputasi dengan nilai rata-rata seluruh data
dapat membawa informasi masa depan dan menutupi pola hilang; karena jumlah
baris yang dibuang kecil, pengambilan ini lebih ketat secara metodologis.

## 3. Formulasi Model

Untuk pengamatan $i$ pada tanggal $t$, model linear:

$$
\hat{y}_{t+1} = \beta_0 + \sum_{j=1}^{p}\beta_j x_{t,j} + \varepsilon_t.
$$

- Set baseline: $p=8$, dengan $x$ berisi `Tn`, `Tx`, `Tavg`, `RH_avg`,
  `RR`, `ff_x`, `ddd_x`, `ff_avg`.
- Set improved: $p=10$, dengan lima fitur saat ini dan lima lag satu hari:
  `Tx_lag1`, `Tavg_lag1`, `RH_avg_lag1`, `RR_lag1`, `ddd_x_lag1`.
- Naive: $\hat{y}_{t+1}=\bar{y}_{\text{latih}}$.

Estimator ordinary least squares meminimalkan kuadrat residu. Implementasi
memakai `LinearRegression` scikit-learn (basis SVD), bukan invers matriks
eksplisit. Prediksi negatif dipotong menjadi nol karena curah hujan tidak
negatif; pelipatanan ini dilakukan sebelum metrik.

## 4. Protokol Backtest

Digunakan jendela memperluas tanpa shuffling:

- Pelatihan awal: 2.190 baris (sekitar 6 tahun).
- Setiap putaran uji: 90 baris.
- Model dilatih ulang pada semua data sebelum blok uji.
- Blok uji terakhir dapat berisi 12 baris karena sisa data.
- Tidak ada data dari masa depan yang digunakan dalam pelatihan.

Ini meniru prosedur penggunaan aktual: untuk meramal hari $t+1$, model
hanya boleh melihat data sampai $t$. Metrik dilaporkan per blok dan pada
gabungan semua blok.

## 5. Metrik

Dengan $y_i$ aktual dan $\hat{y}_i$ prediksi:

$$
\text{RMSE}=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2},
$$

$$
\text{MAE}=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat{y}_i|,
$$

$$
\text{TAE}=\sum_{i=1}^{n}|y_i-\hat{y}_i|,
$$

$$
R^2=1-\frac{\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}{\sum_{i=1}^{n}(y_i-\bar{y})^2}.
$$

MAPE standar:

$$
\text{MAPE}=\frac{100\%}{n}\sum_{i=1}^{n}\left|\frac{y_i-\hat{y}_i}{y_i}\right|,
$$

dengan nilai $y_i=0$ diabaikan. Karena curah hujan memiliki banyak nol,
MAPE standar dapat menjadi sangat besar dan tidak stabil.

Rumus yang dipakai notebook asli adalah:

$$
\text{MAPE}_{\text{bias}}=
\left|\frac{\bar{y}-\overline{\hat{y}}}{\bar{y}}\right|\times 100\%.
$$

Metrik ini mengukur kecenderungan over/underprediction agregat, bukan galat
persentase per pengamatan. Keduanya dilaporkan agar pembaca dapat membedakan
keduanya.

## 6. Analisis Banjir

Notebook asli menghitung:

$$
\text{potensi banjir}=\min\left(100,\frac{\hat{y}}{46}\times 100\right).
$$

Ambang 46 mm adalah heuristik, bukan hasil kalibrasi terhadap kejadian banjir.
Labelnya: ≤ 50% tidak berpotensi; ≤ 75% genangan/selokan meluap; > 75%
berpotensi banjir. Bagian ini disajikan sebagai ilustrasi dan bukan rekomendasi
operasional.

## 7. Reproduksi dan Uji

- `python scripts/run_experiment.py` menjalankan seluruh pipeline dan menulis
  tabel/figur ke `results/`.
- `pytest -q` menjalankan uji data, fitur, model, metrik, backtest, dan
  alur end-to-end pada data sintetis.
- Model linear deterministik; tidak ada randomisasi pelatihan. Urutan data
  diurutkan berdasarkan tanggal.
- Penambahan `naive` memberi pembanding klaim yang setara pada tanggal uji.

## 8. Perbedaan dari Notebook Asli

1. MAPE: notebook asli memakai rumus bias rata-rata dan menyebutnya MAPE;
   versi ini melaporkan MAPE standar dan MAPE bias terpisah.
2. Evaluasi akhir: notebook asli memakai variabel backtest pertama pada sel
   evaluasi kedua; versi ini memakai hasil improved.
3. Imputasi 39,6 dihapus; baris hilang dibuang.
4. Himpunan uji dijadikan sejajar melalui himpunan baris bersama.
5. Ditambahkan pembanding naive dan analisis per fold.
6. Contoh parameter yang tampak terstandardisasi dihapus karena tidak konsisten
   dengan skala model mentah.
7. Analisis banjir diberi catatan heuristik.
