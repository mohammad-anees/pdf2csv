# =====================
# cli.py
# =====================
import typer
from multiprocessing import Pool, cpu_count
from pathlib import Path
from writer import CSVWriter
from worker import process_pdf
from extractor.fields import FIELDS
from tqdm import tqdm

app = typer.Typer()

@app.command()
def extract(
    input_dir: Path,
    out: Path = Path("output.csv"),
    workers: int = max(cpu_count() - 1, 1),
    limit: int = None
):
    pdfs = list(input_dir.glob("*.pdf"))
    if limit:
        pdfs = pdfs[:limit]

    writer = CSVWriter(out, list(FIELDS.keys()) + ["error_fields"])

    with Pool(processes=workers) as pool:
        for data, _ in tqdm(pool.imap_unordered(process_pdf, pdfs), total=len(pdfs)):
            writer.write(data)

if __name__ == "__main__":
    app()