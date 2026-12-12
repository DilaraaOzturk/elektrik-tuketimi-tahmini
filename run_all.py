from pathlib import Path
import sys
import os
import json
import time
import argparse
import tempfile

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent

NOTEBOOKS = [
    "01_eda.ipynb",
    "02_onisleme.ipynb",
    "03_model_denemesi.ipynb",
    "04_altyapi_baseline_cv.ipynb",
    "05_arima_sarima.ipynb",
    "06_hiperparametre_optimizasyonu.ipynb",
    "06_hiperparametre_optimizasyonu_deneme2.ipynb",
    "06e_karma_optimizasyon_devam.ipynb",
    "07_ablation_analizi.ipynb",
    "08_final_degerlendirme.ipynb",
]


def main():
    parser = argparse.ArgumentParser(
        description="Elektrik tüketimi tahmini proje çalıştırıcısı"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Notebook dosyalarını kontrol et, deneyleri çalıştırma."
    )
    args = parser.parse_args()

    os.chdir(ROOT)

    print("=" * 60)
    print("ELEKTRİK TÜKETİMİ TAHMİNİ")
    print("Proje:", ROOT)
    print("Python:", sys.executable)
    print("Ana SEED: 7014")
    print("=" * 60)

    # Gerekli notebook dosyalarının kontrolü
    missing = []

    for name in NOTEBOOKS:
        path = ROOT / "notebooks" / name

        if path.is_file():
            print("[OK]", name)
        else:
            print("[EKSİK]", name)
            missing.append(name)

    if missing:
        raise FileNotFoundError(
            "Eksik notebook dosyaları: " + ", ".join(missing)
        )

    # Yalnızca dosya kontrolü
    if args.check:
        print("\nDosya kontrolü başarılı.")
        print("Hiçbir deney çalıştırılmadı.")
        return

    from src.download_data import download

    total_start = time.perf_counter()

    # Veri setini indir / mevcut veriyi kullan
    download()

    out = ROOT / "results" / "executed_notebooks"
    out.mkdir(parents=True, exist_ok=True)

    log_path = out / "execution_log.json"
    execution_log = []

    # Aktif Python ortamına ait geçici kernel
    with tempfile.TemporaryDirectory() as tmp:

        kernel_name = "electricity-project"
        kernel_dir = Path(tmp) / "kernels" / kernel_name
        kernel_dir.mkdir(parents=True)

        kernel_spec = {
            "argv": [
                sys.executable,
                "-m",
                "ipykernel_launcher",
                "-f",
                "{connection_file}"
            ],
            "display_name": "Electricity Project",
            "language": "python"
        }

        (kernel_dir / "kernel.json").write_text(
            json.dumps(kernel_spec),
            encoding="utf-8"
        )

        old_path = os.environ.get("JUPYTER_PATH")

        os.environ["JUPYTER_PATH"] = (
            tmp + os.pathsep + old_path
            if old_path else tmp
        )

        try:
            for i, name in enumerate(NOTEBOOKS, start=1):

                path = ROOT / "notebooks" / name
                start = time.perf_counter()

                print("\n" + "-" * 60)
                print(
                    f"[{i}/{len(NOTEBOOKS)}] Çalışıyor: {name}",
                    flush=True
                )

                nb = nbformat.read(path, as_version=4)

                client = NotebookClient(
                    nb,
                    timeout=-1,
                    kernel_name=kernel_name,
                    allow_errors=False,
                    resources={
                        "metadata": {
                            "path": str(path.parent)
                        }
                    }
                )

                status = "completed"
                error = None

                try:
                    client.execute()

                except Exception as exc:
                    status = "failed"
                    error = str(exc)

                    print(
                        f"HATA: {name}",
                        flush=True
                    )
                    raise

                finally:
                    elapsed = time.perf_counter() - start

                    # Orijinal notebook değiştirilmez.
                    nbformat.write(nb, out / name)

                    execution_log.append({
                        "notebook": name,
                        "status": status,
                        "elapsed_seconds": round(elapsed, 2),
                        "elapsed_minutes": round(elapsed / 60, 2),
                        "error": error
                    })

                    log_path.write_text(
                        json.dumps(
                            execution_log,
                            ensure_ascii=False,
                            indent=4
                        ),
                        encoding="utf-8"
                    )

                    print(
                        f"Durum: {status} | "
                        f"Süre: {elapsed / 60:.2f} dakika",
                        flush=True
                    )

        finally:
            if old_path is None:
                os.environ.pop("JUPYTER_PATH", None)
            else:
                os.environ["JUPYTER_PATH"] = old_path

    total_elapsed = time.perf_counter() - total_start

    print("\n" + "=" * 60)
    print("TÜM AŞAMALAR TAMAMLANDI")
    print(f"Toplam süre: {total_elapsed / 60:.2f} dakika")
    print("Çalıştırılan notebook'lar:", out)
    print("Çalıştırma günlüğü:", log_path)
    print("=" * 60)


if __name__ == "__main__":
    main()
