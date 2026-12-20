# Data: curah hujan harian Kota Semarang

## File

- `weather_semarang.csv` — 2.677 baris harian, 1 Januari 2017 sampai 30 April 2024.

## Sumber

Data diunduh dari tautan Google Drive yang dirujuk notebook asli:

`https://drive.google.com/uc?export=download&id=1NJhxNWsu4p1plfdgZEDzQJjgSqMk-aQ3`

Kolom dan penafsirannya mengikuti keterangan di notebook asli:

| Kolom | Arti | Satuan |
|-------|------|--------|
| Tn | Temperatur minimum | °C |
| Tx | Temperatur maksimum | °C |
| Tavg | Temperatur rata-rata | °C |
| RH_avg | Kelembapan rata-rata | % |
| RR | Curah hujan | mm |
| ss | Lamanya penyinaran matahari | jam |
| ff_x | Kecepatan angin maksimum | m/s |
| ddd_x | Arah angin saat kecepatan maksimum | ° |
| ff_avg | Kecepatan angin rata-rata | m/s |
| ddd_car | Arah angin terbanyak | ° |

Kode sentinel: `8888` = data tidak terukur, `9999` = tidak ada data.
Keduanya diperlakukan sebagai NaN dan tidak diperlakukan sebagai angka.

## Catatan lisensi dan penggunaan

Sumber data adalah unggahan publik yang dipakai dalam notebook asli. Lisensi
eksplisit tidak tercantum pada berkas yang diunduh. Pengguna proyek perlu
memastikan kembali kelayakan lisensi sebelum distribusi ulang. Data ini
cukup kecil (sekitar 130 KB) dan disertakan agar eksperimen dapat dijalankan
secara lokal.

## Pemulihan data

Tidak ada imputasi pada pipeline. Baris dengan nilai hilang pada prediktor
atau target dibuang. Pada data asli, hilangnya hanya beberapa baris, sehingga
dampaknya kecil dan dapat dihitung ulang.
