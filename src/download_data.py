from pathlib import Path
from urllib.request import urlopen
from tempfile import TemporaryDirectory
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip'

def download():
    dest = ROOT/'data'/'raw'/'household_power_consumption.txt'
    if dest.is_file() and dest.stat().st_size > 0:
        print('Ham veri mevcut:', dest)
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        archive = Path(tmp)/'data.zip'
        with urlopen(URL, timeout=120) as response, archive.open('wb') as out:
            shutil.copyfileobj(response, out)
        with zipfile.ZipFile(archive) as z:
            matches = [p for p in z.namelist() if Path(p).name == dest.name]
            if len(matches) != 1: raise ValueError('Beklenen ham dosya bulunamadı')
            temp = Path(tmp)/dest.name
            with z.open(matches[0]) as source, temp.open('wb') as out:
                shutil.copyfileobj(source, out)
            shutil.copyfile(temp, dest)
    return dest

if __name__ == '__main__':
    download()
