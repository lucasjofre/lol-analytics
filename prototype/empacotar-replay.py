import sys
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

pasta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads"
nomes = "map11 Ambessa Elise Ahri Teemo Karma Mordekaiser Quinn Ezreal Samira Leona"
arquivos = [pasta / f"{nome}.png" for nome in nomes.split()]
faltando = [p.name for p in arquivos if not p.is_file()]
if faltando:
    sys.exit(f"Faltam em {pasta}: {', '.join(faltando)}")

destino = pasta / f"BR1_3314453300-{datetime.now():%Y%m%d-%H%M%S}.zip"
with ZipFile(destino, "x") as pacote:
    for arquivo in arquivos:
        pacote.write(arquivo, arquivo.name)
print(destino)
