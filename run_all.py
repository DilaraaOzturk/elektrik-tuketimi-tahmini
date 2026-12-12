from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient
from src.download_data import download

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ['01_eda.ipynb', '02_onisleme.ipynb', '03_model_denemesi.ipynb', '04_altyapi_baseline_cv.ipynb']

def main():
    download()
    out = ROOT/'results'/'executed_notebooks'
    out.mkdir(parents=True, exist_ok=True)
    for name in NOTEBOOKS:
        p = ROOT/'notebooks'/name
        print('Çalışıyor:', name, flush=True)
        nb = nbformat.read(p, as_version=4)
        # Kurulu python3 kernelinin mevcut proje ortamına ait olması gerekir.
        client = NotebookClient(nb, timeout=-1, kernel_name='python3', resources={'metadata': {'path': str(p.parent)}})
        try:
            client.execute()
        finally:
            nbformat.write(nb, out/name)
    print('Tamamlandı:', out)

if __name__ == '__main__':
    main()
