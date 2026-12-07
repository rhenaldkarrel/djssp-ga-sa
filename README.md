# Penjadwalan Dinamis Job Shop dengan Hybrid GA-SA

Program ini menyelesaikan *Dynamic Job Shop Scheduling Problem* (DJSSP) pada sepuluh instance (LA01–LA10) dengan **Genetic Algorithm (GA)** yang dilanjutkan **Simulated Annealing (SA)**. Tujuannya meminimalkan **makespan (Cmax)**.

> **Baca sebelum menulis hasil:** sebagian data job berbeda dari sumber OR-Library. Lihat [Hal yang wajib dicek](#hal-yang-wajib-dicek-sebelum-menulis).

## Daftar isi

1. [Isi folder](#isi-folder)
2. [Persiapan](#persiapan)
3. [Menjalankan program](#menjalankan-program)
4. [Cara kerja algoritma](#cara-kerja-algoritma)
5. [Data](#data)
6. [Mengubah-ubah untuk eksperimen](#mengubah-ubah-untuk-eksperimen)
7. [Uji pengaruh parameter](#uji-pengaruh-parameter)
8. [Membaca hasil](#membaca-hasil)
9. [Hal yang wajib dicek sebelum menulis](#hal-yang-wajib-dicek-sebelum-menulis)
10. [Panduan menulis skripsi](#panduan-menulis-skripsi)
11. [Pertanyaan yang mungkin muncul saat sidang](#pertanyaan-yang-mungkin-muncul-saat-sidang)
12. [Masalah umum](#masalah-umum)

## Isi folder

| File / folder | Isi |
|---|---|
| `skenario_dinamis_gabung.py` | Program utama: LA01–LA10 dalam satu loop |
| `skenario_dinamis_gabung.ipynb` | Versi notebook dari program utama |
| `skenario_uji_parameter.py` | Uji pengaruh parameter, satu parameter per percobaan |
| `skenario_uji_parameter.ipynb` | Versi notebook dari uji parameter |
| `skenario_dinamis.py` | Versi asal (program disalin per instance), disimpan sebagai arsip |
| `output/` | Salinan grafik dan `hasil.txt` dari program utama |
| `output/uji_parameter/` | Hasil uji parameter |

**Notebook dan `.py` berdiri sendiri-sendiri.** Perubahan di salah satunya tidak ikut ke yang lain. `skenario_uji_parameter.py` dan `skenario_uji_parameter.ipynb` sama-sama membaca `skenario_dinamis_gabung.py`, bukan notebook utamanya, jadi file itu harus ada di folder yang sama. Keduanya menulis ke `output/uji_parameter/hasil_mentah.csv` yang sama.

## Persiapan

Butuh Python 3 dengan `numpy` dan `matplotlib`:

```powershell
py -m pip install matplotlib numpy
```

## Menjalankan program

### Program `.py`

```powershell
py -X utf8 skenario_dinamis_gabung.py > hasil.txt
```

- Teks masuk ke `hasil.txt`. Tanpa `> hasil.txt`, teks tampil di layar.
- `-X utf8` mencegah error encoding, karena log detail memuat karakter `Δ`.
- Tidak ada jendela grafik yang muncul. Semua grafik disimpan sebagai PNG.
- File disimpan di **folder tempat perintah dijalankan**, bukan otomatis di `output/`. Nama yang sama akan ditimpa.

### Notebook

1. Buka `skenario_dinamis_gabung.ipynb` di VS Code, Jupyter, atau Google Colab.
2. Jalankan **semua sel dari atas ke bawah** (*Run All*).
3. Grafik tampil di bawah sel dan juga disimpan sebagai PNG.

Sel `if __name__ == "__main__":` adalah bagian yang paling lama. Sel perbandingan setelahnya membutuhkan hasil sel itu. Setelah mengubah sesuatu, jalankan lagi dari atas. Di Colab, unduh hasil sebelum runtime berakhir.

### Google Colab

**Notebook utama** berdiri sendiri:

1. Di [colab.research.google.com](https://colab.research.google.com), pilih **File → Upload notebook**, lalu pilih `skenario_dinamis_gabung.ipynb`.
2. Pilih **Runtime → Run all**.
3. Grafik tampil di bawah sel. File PNG-nya ada di panel **Files** dan bisa diunduh dari sana.

**Notebook uji parameter** membaca data dan algoritma dari `skenario_dinamis_gabung.py`, jadi file itu harus ada di folder yang sama. Google Drive dipakai supaya hasil tidak hilang saat runtime berakhir:

1. Unggah `skenario_dinamis_gabung.py` dan `skenario_uji_parameter.ipynb` ke satu folder di Google Drive, misalnya `skripsi`.
2. Buka notebook itu dari Drive dengan **Open with → Google Colaboratory**.
3. Tambahkan sel di paling atas dan jalankan:
   ```python
   from google.colab import drive
   drive.mount('/content/drive')
   %cd /content/drive/MyDrive/skripsi
   ```
4. Uji dulu dengan satu run: di sel *Jalankan pengujian* ubah `MAKS = None` menjadi `MAKS = 1`, lalu **Run all**.
5. Kembalikan `MAKS = None`, lalu **Run all** untuk menjalankan semua run yang belum ada.
6. Hasil ada di folder Drive tersebut, di `output/uji_parameter/`.

Jika runtime terputus, hasil tiap run yang selesai sudah ada di `hasil_mentah.csv`. Buka notebook lagi, jalankan sel Drive, lalu **Run all**: run yang sudah ada dilewati.

Setelah `skenario_dinamis_gabung.py` berubah, unggah ulang file itu ke Drive dan hapus `output/uji_parameter/hasil_mentah.csv` sebelum menjalankan ulang. Waktu komputasi hanya bisa dibandingkan jika semua run diukur di komputer yang sama, jadi angka waktu untuk skripsi sebaiknya tidak dicampur antara Colab dan laptop.

### File yang dihasilkan

| File | Jumlah | Isi |
|---|---|---|
| `LAxx_convergence_round1.png` | 10 | Konvergensi GA dan SA, jadwal awal |
| `LAxx_convergence_round2.png` | 10 | Konvergensi GA dan SA, rescheduling |
| `LAxx_gantt_chart.png` | 10 | Jadwal final gabungan kedua putaran |
| `konvergensi_GA.png` | 1 | GA semua instance, rescheduling |
| `konvergensi_SA.png` | 1 | SA semua instance, rescheduling |
| `konvergensi_gabungan_GASA.png` | 1 | GA lalu SA dalam satu grafik |

Teks output memuat, per instance: operasi frozen dan waktu tersedia mesin, tabel jadwal final, serta ringkasan Cmax per putaran. Di bagian akhir ada perbandingan GA dan GA-SA.

## Cara kerja algoritma

### Alur

```
Jadwal awal (tau = 0)          : job dengan release = 0  -> GA -> SA
Job baru datang (tau = release): tahan operasi yang sudah mulai
                                 sisa operasi + job baru -> GA -> SA
Jadwal final                   : gabungan keduanya
```

### Representasi dan decoding

- **Kromosom** (`generate_random_chromosome`): daftar nomor job. Tiap job muncul sebanyak sisa operasinya. Kemunculan ke-*k* berarti operasi ke-*k*.
- **Decode** (`decode_chromosome`): gen dibaca dari kiri ke kanan, `start = max(job siap, mesin bebas)`, `finish = start + durasi`. Ini *semi-active schedule*: celah kosong di mesin tidak diisi mundur.
- **Fitness** (`fitness`): `Cmax` jadwal hasil decode.

**Penanganan kendala.** Setiap permutasi menghasilkan jadwal yang layak. Urutan operasi dijaga oleh "job siap" dan larangan tumpang tindih dijaga oleh "mesin bebas". Tidak ada penalti atau perbaikan jadwal, sehingga tidak perlu validasi manual.

### Genetic Algorithm (`run_ga`)

1. Populasi awal acak sebanyak `N_pop`.
2. Diulang `N_gen` kali:
   - hitung Cmax tiap individu, catat yang terbaik;
   - **elitisme**: `elitism` individu terbaik disalin ke generasi berikutnya;
   - sampai populasi penuh: pilih dua induk dengan **roulette wheel** (peluang sebanding `1/Cmax`), lakukan **POX** dengan peluang `p_c` (selain itu anak = salinan induk 1), lalu **mutasi** dengan peluang `p_m` (*swap* atau *insertion*, masing-masing 50%).
3. Keluaran: kromosom terbaik yang pernah ditemukan.

**POX:** himpunan job dibagi acak menjadi dua. Gen kelompok pertama tetap di posisi induk 1, sisanya diisi mengikuti urutan di induk 2.

Anak yang dibentuk pada iterasi terakhir tidak masuk perhitungan solusi terbaik, jadi populasi yang dievaluasi adalah populasi awal ditambah `N_gen - 1` generasi turunan.

### Simulated Annealing (`run_sa`)

1. Mulai dari solusi terbaik GA, suhu `T = T0`.
2. Selama `T > T_min`, lakukan `L` iterasi:
   - buat tetangga (*swap* atau *insertion*, masing-masing 50%);
   - `Δ = Cmax tetangga - Cmax sekarang`;
   - terima jika `Δ <= 0`, atau dengan peluang `exp(-Δ/T)`;
   - simpan solusi terbaik.
3. Setelah `L` iterasi, `T = alpha × T`.

Dengan nilai bawaan ada 90 level suhu × 50 = **4.500 iterasi** per putaran.

### Rescheduling (`DJSSPSolver._prepare_next_round`)

Pada saat `tau` (waktu datang job baru):

- Operasi dengan `start < tau` **dipertahankan**.
- Di antaranya, yang masih berjalan (`finish > tau`) ditandai **frozen** dan diselesaikan dulu (tidak dipotong).
- Tiap mesin tersedia pada `tau`, atau pada waktu selesai operasi frozen di mesin itu.
- Job lama siap pada waktu selesai operasi terakhirnya yang dipertahankan. Job baru siap pada `tau`.
- **Semua operasi yang belum mulai**, termasuk yang `start`-nya tepat di `tau`, dijadwalkan ulang bersama job baru.

### Seed

| Putaran | Seed |
|---|---|
| 1 (jadwal awal) | `SEED_INITIAL` |
| r (rescheduling) | `SEED_RESCHEDULE + r` |

Seed, data, parameter, dan kode yang sama menghasilkan jadwal yang sama.

## Data

Semua data ada di `INSTANCES`. Satu job ditulis seperti ini:

```python
1: {"release": 0, "ops": [("m2",21), ("m1",53), ("m5",95), ("m4",55), ("m3",34)]},
```

`release` adalah waktu datang. `ops` adalah urutan `(mesin, waktu proses)`.

| Instance | Job awal | Job baru | Mesin |
|---|---|---|---|
| LA01–LA05 | 10 | 10 | 5 |
| LA06–LA10 | 15 | 15 | 5 |

**Job baru** merupakan susunan ulang urutan operasi dari job awal:

- LA01–LA05 memakai **satu set job baru yang sama**, yaitu susunan ulang job awal LA01.
- LA06–LA10 memakai **satu set job baru yang sama**, yaitu susunan ulang job awal LA06 (data OR-Library).

**Waktu datang** ditulis tetap di data. Nilainya sekitar 75% dari makespan jadwal awal yang dihasilkan program dengan seed bawaan.

## Mengubah-ubah untuk eksperimen

**Sebelum bereksperimen:** salin hasil yang ingin disimpan, atau commit dulu, karena nama file keluaran sama dan akan ditimpa.

| Ingin mengubah | Bagian | Catatan |
|---|---|---|
| Parameter GA | `GA_PARAMS` | `elitism` tidak melebihi `N_pop` |
| Parameter SA | `SA_PARAMS` | `0 < alpha < 1`, `T_min > 0` |
| Seed | `SEED_INITIAL`, `SEED_RESCHEDULE` | |
| Log detail | `VERBOSE` | Perkecil `N_pop` dan `N_gen` dulu |
| Data job | `INSTANCES` | Semua job baru punya `release > 0` |
| Waktu datang | `release` tiap job baru | Lihat catatan di bawah |
| Mesin | `MACHINES` | Cocokkan dengan nama mesin di data |

**Mencoba satu instance saja:** di bagian program utama, ganti `INSTANCES.items()` dengan `[("LA01", INSTANCES["LA01"])]`. Bagian perbandingan di akhir mengharapkan LA01–LA10, jadi akan berhenti dengan `KeyError` setelah instance itu selesai. Grafik dan tabel instance tersebut sudah tersimpan sebelum itu.

**Menambah atau mengurangi instance:** sesuaikan juga `daftar_instance` pada bagian perbandingan dan grafik.

**Beberapa gelombang kedatangan:** beri `release` berbeda pada kelompok job baru. `DJSSPSolver` melakukan rescheduling di tiap waktu datang. Perhatikan bahwa bagian perbandingan memakai putaran terakhir, grafik gabungan memakai putaran ke-2 (`indeks_putaran`), dan ringkasan uji parameter hanya memuat putaran 1 dan 2.

**Lebih dari 30 job:** warna Gantt chart mulai berulang.

**Membuat hitungan manual (mis. `N_pop=4`, `N_gen=2`):** ubah parameter, set `VERBOSE = True`, jalankan satu instance, dan simpan teksnya. Log memuat tabel decode, probabilitas seleksi, crossover, mutasi, dan tiap iterasi SA. Set `elitism` lebih kecil dari `N_pop` (mis. 1), karena `elitism` yang sama dengan atau lebih besar dari `N_pop` membuat tidak ada anak yang dibentuk.

## Uji pengaruh parameter

Metodenya **one-factor-at-a-time (OFAT)**: satu parameter diubah, delapan lainnya tetap di nilai awal.

### Menjalankan

```powershell
py -X utf8 skenario_uji_parameter.py
```

```powershell
py -X utf8 skenario_uji_parameter.py --maks 1
```

```powershell
py -X utf8 skenario_uji_parameter.py --ringkas
```

Perintah pertama menjalankan semua yang belum ada lalu meringkas. `--maks 1` membatasi satu run. `--ringkas` hanya membuat ulang ringkasan dan grafik. Satu **run** = satu konfigurasi + satu seed, mencakup LA01–LA10.

Versi notebook: buka `skenario_uji_parameter.ipynb` dari folder ini, lalu jalankan sel dari atas ke bawah. Sel *Jalankan pengujian* memakai `MAKS = None` untuk semua run, atau angka (mis. `1`) untuk membatasi, setara dengan `--maks`. Sel *Ringkasan dan grafik* setara dengan `--ringkas`.

### Pengaturan

| Pengaturan | Arti |
|---|---|
| `NILAI_UJI` | Daftar nilai tiap parameter |
| `JUMLAH_PERCOBAAN` | Banyak seed per konfigurasi |
| Nilai awal | Dibaca dari `GA_PARAMS` dan `SA_PARAMS` di program utama |

Percobaan ke-*i* memakai `SEED_INITIAL + i - 1` dan `SEED_RESCHEDULE + i - 1`. Semua konfigurasi memakai seed yang sama, sehingga hasilnya berpasangan. Percobaan 1 sama dengan seed program utama.

Jumlah konfigurasi = 1 (semua nilai awal) + jumlah seluruh variasi. Dengan 9 parameter × 3 nilai: 1 + 9 × 2 = 19. Dengan 5 nilai: 1 + 9 × 4 = 37.

### Menambah nilai atau percobaan

Tambahkan ke `NILAI_UJI` (mis. `"N_pop": [50, 75, 100, 125, 150]`) atau naikkan `JUMLAH_PERCOBAAN`, lalu jalankan lagi. Hanya yang belum ada di `hasil_mentah.csv` yang dihitung.

**Hapus `hasil_mentah.csv` dan ulang dari awal** jika data job, `release`, algoritma, atau seed dasar berubah. Program hanya mengenali hasil lama dari nilai parameter dan nomor percobaan.

### Menjaga waktu komputasi tetap adil

- Satu komputer, satu proses, laptop tercolok, tidak sleep.
- Tidak menjalankan pekerjaan berat bersamaan, dan kondisinya tidak diubah di tengah jalan.
- Jika ada percobaan yang waktunya jauh berbeda, hapus baris percobaan itu dari `hasil_mentah.csv` lalu jalankan lagi. Cmax-nya harus sama persis.

Yang diukur adalah waktu fungsi `run_ga` dan `run_sa`. Grafik dan persiapan rescheduling tidak termasuk. Waktu GA mencakup decode kedua tiap anak yang hanya dipakai untuk mencetak tabel saat `VERBOSE = True`, serta penyusunan teks log.

### Keluaran

| File | Isi |
|---|---|
| `hasil_mentah.csv` | Satu baris per konfigurasi, percobaan, instance, putaran |
| `ringkasan.csv` | Rata-rata, standar deviasi, terbaik, dan waktu per nilai |
| `pengaruh_<parameter>.png` | Kiri: rata-rata Cmax GA dan GA-SA. Kanan: waktu. Rata-rata LA01–LA10, putaran rescheduling |

Kolom `ringkasan.csv`:

| Kolom | Arti |
|---|---|
| `parameter`, `nilai` | Yang sedang diuji |
| `instance`, `putaran` | 1 = jadwal awal, 2 = rescheduling |
| `jumlah_percobaan` | Banyak seed yang masuk hitungan |
| `rata_cmax_ga`, `rata_cmax_gasa` | Rata-rata Cmax |
| `std_cmax_ga`, `std_cmax_gasa` | Standar deviasi sampel |
| `terbaik_cmax_ga`, `terbaik_cmax_gasa` | Cmax terkecil dari semua percobaan |
| `rata_waktu_ga_detik`, `rata_waktu_sa_detik`, `rata_waktu_total_detik` | Rata-rata waktu per instance per putaran |

Untuk tabel Cmax akhir skripsi, pakai **putaran 2**.

## Membaca hasil

- **Cmax putaran 1:** makespan jadwal job awal saja (kondisi statis).
- **Cmax putaran 2:** makespan setelah job baru masuk. Ini makespan akhir.
- **GA akhir vs GA-SA akhir:** SA mulai dari solusi terbaik GA dan menyimpan yang terbaik, jadi GA-SA tidak mungkin lebih buruk. Selisihnya adalah **tambahan perbaikan dari SA**.
- **Persentase perbaikan:** `(GA - GASA) / GA × 100%`.
- **Grafik gabungan:** nilai dinormalisasi terhadap Cmax terbaik generasi pertama GA (= 100%). GA dan SA diberi lebar sumbu yang sama walaupun jumlah langkahnya jauh berbeda, jadi grafik ini **tidak** untuk membandingkan kecepatan konvergensi.
- **Gantt chart:** warna = job, arsir = operasi frozen. Operasi yang sangat pendek berlabel sangat kecil; lihat tabel jadwal di teks output.

## Hal yang wajib dicek sebelum menulis

### 1. Data job yang berbeda dari OR-Library

Job awal dibandingkan dengan [`jobshop1.txt` OR-Library](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/jobshop1.txt) (mesin 0–4 di sumber = `m1`–`m5`). LA01, LA02, LA05, dan LA09 sama persis. Yang berbeda:

| Instance | Job | Operasi ke- | Di program | Di OR-Library |
|---|---|---|---|---|
| LA03 | 6 | 4 | `("m3",92)` | `("m3",89)` |
| LA04 | 10 | 1 | `("m2",54)` | `("m3",54)` |
| LA06 | 15 | 4 | `("m5",1)` | `("m5",9)` |
| LA07 | 7 | 2 | `("m2",63)` | `("m2",39)` |
| LA08 | 5 | 5 | `("m1",16)` | `("m1",15)` |
| LA10 | 10 | 2 | `("m5",10)` | `("m5",20)` |
| LA10 | 15 | 2 | `("m3",26)` | `("m3",36)` |

Putuskan bersama pembimbing: **diperbaiki** (disarankan jika skripsi menyebut memakai benchmark Lawrence) atau **dinyatakan sebagai data modifikasi**.

Jika diperbaiki:

1. Ubah di `skenario_dinamis_gabung.py` dan di notebook.
2. Jalankan program utama, lalu hitung ulang `release` (sekitar 75% makespan jadwal awal yang baru) sesuai aturan yang dipakai, dan jalankan lagi.
3. Hapus `output/uji_parameter/hasil_mentah.csv`, jalankan ulang uji parameter.
4. Ganti semua tabel dan gambar di naskah.

### 2. Asal job baru dan waktu datang

- Jelaskan cara job baru dibentuk dan mengapa satu set dipakai di lima instance.
- Jelaskan aturan waktu datang. Pada seed bawaan, `release` LA02 (512) dan LA06 (692) sedikit di bawah 75% makespan awalnya, sedangkan yang lain pembulatan dari 75%. Samakan aturannya atau jelaskan.
- Waktu datang tetap walaupun seed berubah, sehingga pada uji parameter porsi jadwal yang sudah berjalan saat job datang berbeda antar percobaan.

### 3. Kecocokan dengan Bab III

- Komentar kode merujuk Persamaan 9, 12, 16, Subbab 3.3.1–3.3.4, dan kendala K1, K2, K4, K5. Cocokkan nomornya dengan naskah.
- Definisi frozen di program setara dengan `start < tau < finish`. Operasi dengan `start = tau` dijadwalkan ulang. Jika naskah menulis `start <= tau`, samakan.
- Jika Bab III memuat hitungan manual dengan parameter kecil, nyatakan bahwa itu ilustrasi dan eksperimen memakai parameter lain.

## Panduan menulis skripsi

Ini kerangka umum. **Format, urutan bab, dan uji statistik mengikuti pedoman kampus dan pembimbing.**

### Bab III — Metodologi

Checklist:

- [ ] Definisi masalah: job shop, 5 mesin, kedatangan job baru, tujuan minimasi Cmax
- [ ] Asumsi (sesuai program): satu mesin mengerjakan satu operasi pada satu waktu; urutan operasi job tetap; operasi tidak dipotong; waktu proses pasti; tidak ada waktu setup atau transportasi; mesin tidak rusak
- [ ] Notasi dan kendala (urutan operasi, tidak tumpang tindih, operasi frozen, waktu tersedia mesin)
- [ ] Representasi kromosom dan decoding *semi-active*, dengan contoh kecil
- [ ] GA: populasi awal, fitness, seleksi, POX, mutasi, elitisme, kriteria berhenti
- [ ] SA: solusi awal dari GA, struktur tetangga, kriteria Metropolis, pendinginan geometris, kriteria berhenti
- [ ] Mekanisme rescheduling dan pemicunya (*event-driven*: kedatangan job)
- [ ] Flowchart GA-SA dan flowchart rescheduling
- [ ] Data: sumber, ukuran, cara membentuk job baru, aturan waktu datang
- [ ] Parameter dan nilainya (tabel di bawah)
- [ ] Rancangan eksperimen: OFAT, nilai uji, jumlah percobaan, daftar seed, ukuran kinerja
- [ ] Lingkungan komputasi: prosesor, RAM, sistem operasi, versi Python dan library

Rumus yang sesuai dengan program:

| Hal | Rumus |
|---|---|
| Fungsi tujuan | `min Cmax = min max_j C_j` |
| Waktu mulai operasi | `S = max(C operasi sebelumnya pada job, waktu bebas mesin)` |
| Peluang seleksi | `p_i = (1/Cmax_i) / Σ_k (1/Cmax_k)` |
| Penerimaan SA | `P = 1` jika `Δ <= 0`; `P = exp(-Δ/T)` jika `Δ > 0` |
| Pendinginan | `T_baru = alpha × T` |

Tabel parameter nilai awal:

| Parameter | Arti | Nilai awal | Nilai uji |
|---|---|---|---|
| `N_pop` | ukuran populasi | 100 | 50, 100, 150 |
| `N_gen` | jumlah generasi | 100 | 50, 100, 150 |
| `p_c` | probabilitas crossover | 0,8 | 0,6, 0,8, 0,9 |
| `p_m` | probabilitas mutasi | 0,2 | 0,1, 0,2, 0,3 |
| `elitism` | individu elit | 5 | 1, 5, 10 |
| `T0` | suhu awal | 100 | 50, 100, 200 |
| `T_min` | suhu akhir | 1 | 0,1, 1, 5 |
| `alpha` | laju pendinginan | 0,95 | 0,90, 0,95, 0,99 |
| `L` | iterasi per suhu | 50 | 25, 50, 100 |

Lingkungan komputasi untuk hasil di `output/uji_parameter/`: Intel Core i7-1355U, RAM 16 GB, Windows 11 Pro, Python 3.14.6, matplotlib 3.11.2, numpy 2.5.1. Jika diukur ulang di komputer lain, ganti.

### Bab IV — Hasil dan pembahasan

Urutan yang disarankan:

1. **Verifikasi / contoh perhitungan** dengan data kecil.
2. **Jadwal awal** per instance: Cmax GA, Cmax GA-SA.
3. **Rescheduling:** operasi frozen dan waktu tersedia mesin (contoh satu instance), Cmax akhir, Gantt chart.
4. **Perbandingan GA dan GA-SA:** tabel dan grafik konvergensi.
5. **Analisis parameter:** satu subbab per parameter, berisi tabel, grafik, dan pembahasan.
6. **Waktu komputasi** dan tarik-ulurnya dengan kualitas solusi.
7. **Parameter yang disarankan** beserta alasannya.

Templat tabel hasil per instance:

| Instance | Ukuran (awal + baru) | tau | Cmax awal | GA akhir | GA-SA akhir | Perbaikan (%) |
|---|---|---|---|---|---|---|

Templat tabel per parameter (satu tabel per parameter):

| Instance | Nilai | Terbaik | Rata-rata | Std. dev. | Waktu rata-rata (s) |
|---|---|---|---|---|---|

Cara membahas satu parameter:

1. Apa yang terjadi pada rata-rata Cmax saat nilainya naik atau turun?
2. Apakah GA dan GA-SA berubah searah? SA bisa menutup kelemahan GA.
3. Berapa harga waktunya?
4. Apakah selisihnya lebih besar daripada variasi antar percobaan (standar deviasi)?
5. Mengapa bisa begitu menurut mekanisme algoritma (didukung pustaka)?

**Uji statistik** belum dilakukan program. Tanpa uji, jangan menulis "signifikan". Karena seed-nya berpasangan, kandidat yang umum adalah uji Wilcoxon untuk dua kelompok (mis. GA vs GA-SA) dan uji Friedman untuk tiga nilai atau lebih. Konsultasikan dengan pembimbing.

### Bab V — Kesimpulan dan saran

- Jawab tiap rumusan masalah, satu per satu, dengan angka dari Bab IV.
- Batasi klaim pada instance, nilai parameter, dan seed yang diuji.
- Saran yang sejalan dengan batasan di bawah.

### Batasan penelitian yang perlu dinyatakan

- Satu jenis gangguan (kedatangan job) dan satu gelombang kedatangan per instance.
- Job baru dan waktu datangnya buatan, sehingga Cmax putaran 2 **tidak bisa dibandingkan** dengan nilai optimal atau *best known solution* benchmark Lawrence. Putaran 1 bisa dibandingkan **hanya untuk data yang sama persis** dengan sumbernya.
- Metaheuristik tidak membuktikan optimalitas. Tulis **"solusi terbaik yang ditemukan"**, bukan "solusi optimal".
- OFAT tidak menangkap interaksi antar parameter, dan gabungan nilai terbaik tiap parameter belum tentu terbaik. Jalankan kombinasi itu secara terpisah jika ingin merekomendasikannya (ubah `GA_PARAMS`/`SA_PARAMS`; skrip uji tidak menguji dua perubahan sekaligus).
- GA-SA tidak dibandingkan dengan SA murni, atau dengan GA yang diberi jumlah evaluasi setara. SA menambah waktu dan evaluasi di atas GA.
- Tidak dibandingkan dengan metode rescheduling lain (mis. *right-shift* atau *dispatching rule*).
- Stabilitas jadwal (seberapa banyak jadwal berubah) tidak diukur.
- Waktu komputasi bergantung pada komputer dan implementasi.

### Checklist sebelum dikumpulkan

- [ ] Data di naskah sama dengan data di kode
- [ ] Parameter di naskah sama dengan yang menghasilkan tabel
- [ ] Semua angka berasal dari run terakhir (tidak tercampur versi data lama)
- [ ] Jumlah percobaan dan seed disebutkan
- [ ] Tiap tabel dan gambar dirujuk dan dibahas dalam teks
- [ ] Satuan waktu proses dan waktu komputasi jelas dibedakan
- [ ] Gantt chart dicetak di halaman landscape agar terbaca
- [ ] Spesifikasi komputer dan versi perangkat lunak dicantumkan
- [ ] Sumber benchmark disitasi (instance Lawrence dan OR-Library oleh J. E. Beasley); ambil detail sitasi dari sumber aslinya
- [ ] Kode dilampirkan atau diberi tautan sesuai aturan kampus

## Pertanyaan yang mungkin muncul saat sidang

**Bagaimana kendala ditangani?** Lewat representasi dan decoding: setiap kromosom menghasilkan jadwal layak, tanpa penalti atau perbaikan.

**Mengapa GA digabung SA?** GA mencari secara luas, SA memperdalam pencarian di sekitar solusi terbaik GA dan bisa keluar dari optimum lokal karena sesekali menerima solusi lebih buruk. Buktikan dengan tabel perbandingan.

**Mengapa operasi yang sedang berjalan tidak dijadwalkan ulang?** Program menganggap operasi tidak dapat dipotong (*non-preemptive*).

**Kenapa parameternya segitu?** Rujuk hasil uji parameter dan pustaka. Jika nilai awal bukan yang terbaik pada pengujian, katakan apa adanya.

**Apakah hasilnya optimal?** Tidak bisa dipastikan. Itu solusi terbaik yang ditemukan dari percobaan yang dilakukan.

**Apakah hasilnya bisa diulang?** Bisa, dengan seed, data, parameter, dan kode yang sama.

**Kenapa di sebagian instance SA tidak memperbaiki?** Tunjukkan datanya per instance dan seed. Penyebab pastinya tidak dianalisis program; jangan menyimpulkan tanpa pemeriksaan tambahan.

## Masalah umum

| Gejala | Penyebab / solusi |
|---|---|
| `python` tidak dikenali atau membuka Microsoft Store | Pakai `py` |
| `ModuleNotFoundError: matplotlib` | Jalankan perintah di [Persiapan](#persiapan) |
| `UnicodeEncodeError` saat output dialihkan ke file | Pakai `py -X utf8` |
| `Tee-Object` tidak dikenali | Itu perintah PowerShell; pakai `> hasil.txt` |
| Teks tidak tampil di layar | Normal bila memakai `> hasil.txt` |
| `KeyError: 'LA02'` di bagian akhir | Tidak semua instance dijalankan |
| Output sangat panjang dan lambat | `VERBOSE = True`; set `False` |
| Uji parameter tidak menghitung apa pun | Semua sudah ada di `hasil_mentah.csv` |
