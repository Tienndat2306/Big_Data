"""Tải từng năm từ Harvard Dataverse, giữ lại các CSV đã có."""
import argparse
import bz2
import json
import shutil
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--dest', type=Path, default=Path.home() / "dataexpo")
folder = parser.parse_args().dest
folder.mkdir(exist_ok=True)
api = "https://dataverse.harvard.edu/api/"
files = None
for year in range(1987, 1997):
    csv = folder / f"{year}.csv"
    if not csv.exists():
        archive = csv.with_suffix(".csv.bz2")
        if not archive.exists():
            if files is None:
                url = api + "datasets/:persistentId/?persistentId=doi:10.7910/DVN/HG7NV7"
                meta = json.loads(subprocess.check_output(["curl", "-fsSL", "--retry", "3", url]))
                files = {f["dataFile"]["filename"]: f["dataFile"]["id"]
                         for f in meta["data"]["latestVersion"]["files"]}
            url = api + "access/datafile/" + str(files[archive.name])
            print("Downloading", archive.name, flush=True)
            subprocess.run(["curl", "-fL", "--retry", "3", url, "-o", str(archive)+".part"], check=True)
            Path(str(archive)+".part").replace(archive)
        tmp = csv.with_suffix(".csv.part")
        with bz2.open(archive) as src, tmp.open("wb") as dst:
            shutil.copyfileobj(src, dst, 1024 * 1024)
        tmp.replace(csv)
    with csv.open("rb") as src:
        header = src.readline().strip().replace(b'"', b'').split(b',')
        if len(header) != 29 or header[0] != b'Year' or not src.readline().startswith(str(year).encode()):
            raise ValueError(f"Unexpected DataExpo file: {csv}")
    print(csv.name, csv.stat().st_size, flush=True)
