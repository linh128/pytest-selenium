import time
from pathlib import Path
from pypdf import PdfReader

_PARTIAL_SUFFIXES = (".crdownload", ".part", ".tmp")


def wait_for_download(folder, pattern="*", timeout=15):
    folder = Path(folder)
    end = time.time() + timeout
    while time.time() < end:
        files = [
            f for f in folder.glob(pattern)
            if not f.name.endswith(_PARTIAL_SUFFIXES) and f.stat().st_size > 0
        ]
        partial = [f for f in folder.iterdir() if f.name.endswith(_PARTIAL_SUFFIXES)]
        if files and not partial:
            return max(files, key=lambda f: f.stat().st_mtime)
        time.sleep(0.5)
    raise TimeoutError(
        f"Không có file '{pattern}' nào được tải về '{folder}' sau {timeout}s. "
        f"Hiện có: {[f.name for f in folder.iterdir()]}"
    )


def read_pdf_text(path):
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)
