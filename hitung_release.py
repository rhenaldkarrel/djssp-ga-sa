"""Usulan 'release' job baru: 75% dari makespan awal (putaran 1, SEED_INITIAL).

    py -X utf8 hitung_release.py

Hanya mencetak tabel; tidak mengubah file apa pun. Salin angka usulan ke 'release'
semua job baru di INSTANCES (skenario_dinamis_gabung.py), lalu jalankan ulang program.
"""

import contextlib
import io
from pathlib import Path

PERSEN = 0.75   # ubah di sini bila ingin job baru datang lebih awal / lebih akhir

root = Path(__file__).resolve().parent
src = (root / "skenario_dinamis_gabung.py").read_text(encoding="utf-8")
M = {"__name__": "program_utama"}
exec(compile(src[:src.index('if __name__ == "__main__":')], "skenario_dinamis_gabung.py", "exec"), M)
M["VERBOSE"] = False

print(f"{'Instance':<9}{'Makespan awal':>14}{'Usulan release':>16}{'Release sekarang':>18}")
for nama, data in M["INSTANCES"].items():
    awal = {j: d for j, d in data.items() if d["release"] <= 0}
    solver = M["DJSSPSolver"](awal, M["MACHINES"])   # hanya job awal -> satu putaran
    with contextlib.redirect_stdout(io.StringIO()):
        solver.solve()
    cmax = solver.history[0]["sa_cmax"]
    sekarang = sorted({d["release"] for d in data.values() if d["release"] > 0})
    print(f"{nama:<9}{cmax:>14}{round(PERSEN * cmax):>16}{', '.join(map(str, sekarang)):>18}")
