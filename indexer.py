import json
import re
from pathlib import Path

NOTES_DIR = Path("notes")
INDEX_FILE = Path("index.json")


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def chunk_markdown(path: Path) -> list[dict]:
    content = path.read_text(encoding="utf-8")
    sections = re.split(r"\n(?=##\s)", content)
    chunks = []
    for section in sections:
        text = section.strip()
        if not text:
            continue
        lines = text.splitlines()
        heading = lines[0].lstrip("#").strip() if lines[0].startswith("#") else "General"
        chunks.append({
            "source": path.name,
            "heading": heading,
            "text": text,
            "tokens": tokenize(text),
        })
    return chunks


def build_index() -> None:
    if not NOTES_DIR.exists():
        raise FileNotFoundError(f"Missing folder: {NOTES_DIR}/")

    all_chunks = []
    for md_file in sorted(NOTES_DIR.glob("*.md")):
        all_chunks.extend(chunk_markdown(md_file))

    INDEX_FILE.write_text(json.dumps(all_chunks, indent=2), encoding="utf-8")
    print(f"Indexed {len(all_chunks)} chunks from {len(list(NOTES_DIR.glob('*.md')))} files -> {INDEX_FILE}")


if __name__ == "__main__":
    build_index()
