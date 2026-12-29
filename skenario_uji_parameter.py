"""Uji pengaruh parameter GA-SA, satu parameter diubah per percobaan (OFAT).

    py skenario_uji_parameter.py              jalankan semua yang belum ada, lalu ringkas
    py skenario_uji_parameter.py --maks 1     jalankan 1 run saja
    py skenario_uji_parameter.py --ringkas    hanya buat ulang ringkasan dan grafik

Satu run = satu konfigurasi + satu seed untuk LA01. Hasil disimpan per run ke
output/uji_parameter/hasil_mentah.csv, jadi program boleh dihentikan (Ctrl+C) dan
dijalankan lagi, dan nilai uji boleh ditambah: yang sudah ada tidak diulang.
Kalau algoritma atau data di skenario_dinamis_gabung.py berubah, hapus CSV itu.
Waktu komputasi hanya bisa dibandingkan bila diukur di komputer yang sama.
"""

import argparse
import contextlib
import csv
import io
import statistics
import time
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Ubah di sini. Nilai awal tiap parameter diambil dari program utama. ----
NILAI_UJI = {
    "N_pop": [50, 100, 150],
    "N_gen": [50, 100, 150],
    "p_c": [0.6, 0.8, 0.9],
    "p_m": [0.1, 0.2, 0.3],
    "elitism": [1, 5, 10],
    "T0": [50.0, 100.0, 200.0],
    "T_min": [0.1, 1.0, 5.0],
    "alpha": [0.90, 0.95, 0.99],
    "L": [25, 50, 100],
}
JUMLAH_PERCOBAAN = 10   # percobaan ke-i memakai seed awal + (i - 1)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output" / "uji_parameter"
MENTAH = OUT / "hasil_mentah.csv"

# Ambil definisi (data, GA, SA, solver) dari program utama tanpa menjalankannya.
_src = (ROOT / "skenario_dinamis_gabung.py").read_text(encoding="utf-8")
M = {"__name__": "program_utama"}
exec(compile(_src[:_src.index('if __name__ == "__main__":')], "skenario_dinamis_gabung.py", "exec"), M)
M["VERBOSE"] = False

AWAL = {**M["GA_PARAMS"], **M["SA_PARAMS"]}
SEED_AWAL, SEED_RESCHEDULE = M["SEED_INITIAL"], M["SEED_RESCHEDULE"]
KOLOM = list(AWAL) + ["percobaan", "instance", "putaran", "cmax_ga", "cmax_gasa",
                      "waktu_ga", "waktu_sa"]

_waktu = defaultdict(list)


def _diukur(nama, fungsi):
    def bungkus(*args):
        t = time.perf_counter()
        hasil = fungsi(*args)
        _waktu[nama].append(time.perf_counter() - t)
        return hasil
    return bungkus


M["run_ga"] = _diukur("ga", M["run_ga"])
M["run_sa"] = _diukur("sa", M["run_sa"])


def daftar_konfigurasi():
    """Konfigurasi unik: nilai awal sekali, lalu tiap variasi satu parameter."""
    hasil = [dict(AWAL)]
    for nama, nilai in NILAI_UJI.items():
        hasil += [{**AWAL, nama: v} for v in nilai if v != AWAL[nama]]
    return hasil


def kunci(konfigurasi, percobaan):
    return tuple(float(konfigurasi[p]) for p in AWAL) + (int(percobaan),)


def baca_mentah():
    if not MENTAH.exists():
        return []
    with MENTAH.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def satu_run(konfigurasi, percobaan):
    M["SEED_INITIAL"] = SEED_AWAL + percobaan - 1
    M["SEED_RESCHEDULE"] = SEED_RESCHEDULE + percobaan - 1
    ga = {p: konfigurasi[p] for p in M["GA_PARAMS"]}
    sa = {p: konfigurasi[p] for p in M["SA_PARAMS"]}
    baris = []
    for instance, data in M["INSTANCES"].items():
        _waktu.clear()
        solver = M["DJSSPSolver"](data, M["MACHINES"], ga, sa)
        with contextlib.redirect_stdout(io.StringIO()):
            solver.solve()
        for h, t_ga, t_sa in zip(solver.history, _waktu["ga"], _waktu["sa"]):
            baris.append({**konfigurasi, "percobaan": percobaan, "instance": instance,
                          "putaran": h["round_no"], "cmax_ga": h["ga_cmax"],
                          "cmax_gasa": h["sa_cmax"], "waktu_ga": f"{t_ga:.4f}",
                          "waktu_sa": f"{t_sa:.4f}"})
    return baris


def jalankan(maks):
    OUT.mkdir(parents=True, exist_ok=True)
    selesai = {kunci(b, b["percobaan"]) for b in baca_mentah()}
    # percobaan di loop luar: tiap percobaan selesai = satu set perbandingan lengkap
    antrean = [(k, i) for i in range(1, JUMLAH_PERCOBAAN + 1) for k in daftar_konfigurasi()
               if kunci(k, i) not in selesai]
    antrean = antrean[:maks]
    print(f"Run yang akan dijalankan: {len(antrean)} (sudah ada: {len(selesai)})", flush=True)
    mulai = time.perf_counter()
    for n, (konfigurasi, percobaan) in enumerate(antrean, 1):
        baris = satu_run(konfigurasi, percobaan)
        baru = not MENTAH.exists()
        with MENTAH.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, KOLOM)
            if baru:
                w.writeheader()
            w.writerows(baris)
        berlalu = time.perf_counter() - mulai
        beda = {p: v for p, v in konfigurasi.items() if v != AWAL[p]} or "nilai awal"
        print(f"[{n}/{len(antrean)}] percobaan {percobaan}, {beda} | "
              f"berjalan {berlalu / 60:.1f} menit, perkiraan sisa "
              f"{berlalu / n * (len(antrean) - n) / 60:.0f} menit", flush=True)


def ringkas():
    data = defaultdict(list)
    for b in baca_mentah():
        data[kunci(b, 0)[:-1], b["instance"], int(b["putaran"])].append(b)
    if not data:
        print("Belum ada hasil.")
        return

    tabel = []
    for parameter, nilai in NILAI_UJI.items():
        for v in nilai:
            k = kunci({**AWAL, parameter: v}, 0)[:-1]
            for instance in M["INSTANCES"]:
                for putaran in (1, 2):
                    rows = data.get((k, instance, putaran))
                    if not rows:
                        continue
                    r = {"parameter": parameter, "nilai": v, "instance": instance,
                         "putaran": putaran, "jumlah_percobaan": len(rows)}
                    for kol in ("cmax_ga", "cmax_gasa"):
                        x = [float(b[kol]) for b in rows]
                        r[f"rata_{kol}"] = round(statistics.mean(x), 2)
                        r[f"std_{kol}"] = round(statistics.stdev(x), 2) if len(x) > 1 else 0
                        r[f"terbaik_{kol}"] = int(min(x))
                    for kol in ("waktu_ga", "waktu_sa"):
                        r[f"rata_{kol}_detik"] = round(statistics.mean(float(b[kol]) for b in rows), 3)
                    r["rata_waktu_total_detik"] = round(r["rata_waktu_ga_detik"] + r["rata_waktu_sa_detik"], 3)
                    tabel.append(r)

    with (OUT / "ringkasan.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(tabel[0]))
        w.writeheader()
        w.writerows(tabel)

    for parameter in NILAI_UJI:
        for putaran in (1, 2):
            gambar_parameter(parameter, putaran, [r for r in tabel if r["parameter"] == parameter
                                                  and r["putaran"] == putaran])
    print(f"Ringkasan dan grafik disimpan di: {OUT}")


def gambar_parameter(parameter, putaran, rows):
    """Rata-rata seluruh instance pada satu putaran (1 = jadwal awal, 2 = rescheduling)."""
    lengkap = [v for v in NILAI_UJI[parameter]
               if sum(r["nilai"] == v for r in rows) == len(M["INSTANCES"])]
    if not lengkap:
        return

    def rata(kol, v):
        return statistics.mean(r[kol] for r in rows if r["nilai"] == v)

    x = [str(v) for v in lengkap]
    fig, (kiri, kanan) = plt.subplots(1, 2, figsize=(12, 4.5))
    kiri.plot(x, [rata("rata_cmax_ga", v) for v in lengkap], marker="o", label="GA")
    kiri.plot(x, [rata("rata_cmax_gasa", v) for v in lengkap], marker="s", label="GA-SA")
    kiri.set_ylabel("Rata-rata Cmax (LA01)")
    kiri.legend()
    kanan.plot(x, [rata("rata_waktu_total_detik", v) for v in lengkap], marker="o", color="#a83232")
    kanan.set_ylabel("Rata-rata waktu komputasi (detik)")
    for ax in (kiri, kanan):
        ax.set_xlabel(parameter)
        ax.grid(alpha=0.4)
    nama_putaran, akhiran = {1: ("jadwal awal", "_putaran1"), 2: ("putaran rescheduling", "")}[putaran]
    fig.suptitle(f"Pengaruh {parameter} ({nama_putaran})")
    fig.tight_layout()
    fig.savefig(OUT / f"pengaruh_{parameter}{akhiran}.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--maks", type=int, help="batasi jumlah run")
    ap.add_argument("--ringkas", action="store_true", help="hanya ringkasan")
    args = ap.parse_args()
    assert len(daftar_konfigurasi()) == 1 + sum(len(set(v) - {AWAL[p]}) for p, v in NILAI_UJI.items())
    if not args.ringkas:
        jalankan(args.maks)
    ringkas()
