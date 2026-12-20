# Ramalan Curah Hujan Semarang: Model Linear Sedikit Lebih Baik, tapi Masih Gagal pada Hujan Ekstrem

Curah hujan harian di kota pesisir seperti Semarang punya sifat yang sulit
ditawar: sebagian besar hari tidak hujan, lalu sesekali terjadi hujan deras
yang menyita hampir seluruh variabilitas tahunan. Jika model hanya diuji dengan
rata-rata galat, model yang sering memprediksi nol dan kadang terlalu tinggi
bisa tampak "cukup baik". Penelitian ini melakukan hal yang lebih sempit dan
lebih jujur: membandingkan regresi linear berganda dengan pembanding
rata-rata historis, pada tanggal uji yang identik, dan melaporkan bukan hanya
RMSE.

Data yang dipakai berisi 2.677 observasi harian dari 1 Januari 2017 sampai
30 April 2024. Fitur meliputi temperatur minimum/maksimum/rata-rata, kelembapan,
curah hujan, lama penyinaran, kecepatan dan arah angin. Target adalah curah
hujan hari berikutnya. Kode 8888 dan 9999 pada data asli saya perlakukan sebagai
nilai tidak terukur, bukan angka.

## Dua set fitur, satu protokol uji

Model pertama memakai delapan variabel cuaca saat ini. Model kedua memakai
lima variabel saat ini — suhu, kelembapan, curah hujan, dan arah angin — ditambah
lag satu hari masing-masing, total sepuluh prediktor. Saya juga membuat pembanding
naive yang sekadar menebak rata-rata curah hujan pada periode latih.

Yang penting: ketiga skenario dibangun dari satu himpunan baris bersama. Ini
bukan formalitas. Jika baseline dan improved punya tanggal uji berbeda, perbandingan
RMSE bisa jadi perbandingan dua periode cuaca yang berbeda, bukan dua model.

Protokolnya backtest jendela memperluas. Model dilatih pada 2.190 baris pertama,
 lalu diuji pada 90 hari berikutnya; setelah itu data latih diperluas dan model
dilatih ulang. Tidak ada shuffling. Ini meniru situasi nyata: saat meramal,
kita hanya boleh melihat masa lalu.

## Apa yang Terjadi

Pada 462 tanggal uji yang sama, hasilnya seperti ini:

| Model | RMSE (mm) | MAE (mm) | R² |
|---|---:|---:|---:|
| Baseline (8 fitur) | 15.374 | 7.031 | 0.119 |
| Improved (10 fitur) | 14.930 | 7.001 | 0.169 |
| Naive (rata-rata latih) | 16.401 | 9.425 | -0.003 |

Model improved memang lebih baik: RMSE turun sekitar 2,9% dibaseline dan 9,0%
dibanding naive, sedangkan MAE turun 25,7% dibanding naive. Tapi perbaikan
MAE dibaseline hanya 0,4%. Jadi, penambahan lag bukan amplifikasi besar; ia
menghalus beberapa kesalahan, bukan menciptakan keajaiban.

R² improved 0,169 artinya model menjelaskan sekitar 17% variasi curah hujan
harian. Angka itu tidak besar, dan itu wajar. Curah hujan dipengaruhi banyak
sesuatu yang tidak ada di tabel ini: tekanan atmosfer, kondisi el Niño/La Niña,
topografi, dan convecti lokal.

## Temuan yang Lebih Penting dari RMSE

Saat saya melihat distribusi prediksi, ada dua masalah yang tidak terlihat
dari RMSE rata-rata.

Pertama, model cenderung underprediction agregat. Rata-rata aktual pada
tanggal uji adalah 6,96 mm, sedangkan rata-rata prediksi 5,01 mm. Selisihnya
sekitar -1,95 mm. Model lebih sering "menyapu" ke bawah.

Kedua, model memotong ekstrem. Curah hujan aktual maksimum pada tanggal uji
adalah 203,2 mm, tetapi prediksi maksimum hanya 35,73 mm. Untuk perencanaan
banjir, ini jauh lebih penting daripada selisih rata-rata. Regresi linear
meramal rata-rata bersyarat; ia tidak dirancang untuk menebak puncak
distribusi yang sangat tebal.

Ini konsisten dengan sifat data: 54,5% tanggal uji beraktual nol. Model yang
dipaksa meramal distribusi campuran akan cenderung memprediksi nilai kecil
pada hari-hari kering, dan kehilangan puncak pada hari-hari basah.

## Soal MAPE

Notebook asli menyebut rumus selisih rata-rata aktual dan rata-rata
prediksi, dibagi rata-rata aktual, lalu dikali 100 persen, sebagai MAPE.
Rumus itu sebenarnya mengukur bias rata-rata, bukan galat persentase per
pengamatan. Saya melaporkan keduanya terpisah. MAPE
standar pada data ini sangat besar (267–445%) karena banyak nilai aktual nol
atau kecil; itu bukan berarti model buruk secara absolut, melainkan MAPE
bukan metrik yang tepat untuk data zero-inflated. MAPE bias rata-rata lebih
berguna untuk membaca kecenderungan, tetapi juga tidak seluruh cerita.

Saya juga menambahkan metrik per fold. Kinerja tidak stabil: RMSE berkisar
3,64–25,21 mm dan R² dari -0,205 sampai 0,149. Satu angka agregat bisa
menyesatkan. Ada fold dengan RMSE rendah tetapi R² negatif — kesalahan prediksinya
masih lebih besar daripada varians aktual periode itu — dan ada fold dengan
RMSE tinggi, kemungkinan karena kejadian ekstrem.

## Yang Saya Perbaiki dari Notebook Asli

Ada beberapa masalah metodologis yang tidak boleh diabaikan:

1. Evaluasi akhir di notebook asli memakai variabel backtest pertama, bukan
   hasil model yang sudah dimodifikasi. Akibatnya angka RMSE/MAE yang dicetak
   di akhir masih milik model lama.
2. Ada imputasi nilai 39,6 untuk sisa NaN. Ini nilai rata-rata dataset dan
   dapat membawa informasi masa depan. Versi ini hanya membuang baris yang
   hilang; jumlahnya kecil (25 dari 2.677, atau 0,9%).
3. Contoh parameter di notebook asli tampak terstandardisasi, padahal model
   dilatih pada data mentah. Prediksi contoh itu tidak dapat dipercaya.
4. Analisis banjir memakai ambang 46 mm yang tidak divalidasi dengan data
   kejadian banjir. Saya mempertahankannya hanya sebagai heuristik dan
   memberi catatan tegas.

Yang terakhir penting: model improved menghasilkan prediksi maksimum 35,73 mm.
Dibanding ambang 46 mm, persentase heuristiknya 77,66% dan labelnya
"berpotensi banjir". Tapi ini bukan peringatan banjir yang terkalibrasi.
Tanpa data kejadian dan biaya kerugian, ambang itu tidak boleh dipakai untuk
keputusan nyata.

## Keterbatasan

Ini satu kota dan satu periode. Model linear tidak menangkap non-linearitas,
interaksi, dan musiman secara eksplisit. Tidak ada validasi silang berlapis
atau interval kepercayaan. Tidak ada analisis residual sistematis. Dan yang
paling penting, tidak ada dataset kejadian banjir untuk menguji apakah
prediksi tinggi benar-benar terkait kejadian.

Pengembangan berikutnya saya rencanakan: fitur musiman dan lag tambahan,
model non-linear atau dua bagian (hurdle) untuk zero-inflation, validasi
silang berjendela, metrik khusus cuaca ekstrem, dan kalibrasi ambang dengan
data kerugian.

## Kesimpulan

Regresi linear berganda dengan lag satu hari memberi manfaat nyata dibanding
klaim rata-rata historis, dan sedikit lebih baik dibaseline. Namun, model ini
belum memadai untuk memprediksi curah hujan ekstrem. Kesimpulan itu tidak
dapat dihindari oleh angka RMSE yang agak menarik.

Repositori, notebook bersih, uji, dan laporan lengkap tersedia di GitHub:
`roomforsaa/peramalan-cuaca-kota-semarang`.

Jika Anda bekerja dengan data yang punya banyak nol dan ekor tebal, jangan
berhenti pada RMSE. Lihat bias, lihat ekstrem, dan bandingkan dengan pembanding
sederhana. Kadang penemuan terpenting bukan model yang lebih baik, melainkan
metrik yang tadi salah pertanyaan.
