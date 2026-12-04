import json
import re
from pathlib import Path


CHUNK_SIZE = 1200
CHUNK_OVERLAP = 180


def split_into_chunks(text):
    """
    Split text into chunks with overlapping content.
    """

    text = text.strip()

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(
            start + CHUNK_SIZE,
            text_length
        )

        # Try to end at a word boundary
        if end < text_length:

            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = end - CHUNK_OVERLAP

        start = max(next_start, start + 1)

    return chunks


def chunk_file(cleaned_file, output_dir, law_metadata):
    """
    Create chunks and attach legal metadata.

    Output:
        output/chunks_json/original_filename.json
    """

    cleaned_file = Path(cleaned_file)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / (
        cleaned_file.stem + ".json"
    )

    text = cleaned_file.read_text(
        encoding="utf-8"
    )

    # Extract individual pages
    page_pattern = r"--- PAGE (\d+) ---"

    matches = list(re.finditer(page_pattern, text))

    if not matches:
        raise ValueError(
            f"No page markers found in {cleaned_file.name}"
        )

    all_chunks = []

    chunk_index = 0

    for index, match in enumerate(matches):

        page_number = int(match.group(1))

        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(text)
        )

        page_text = text[start:end].strip()

        if not page_text:
            continue

        page_chunks = split_into_chunks(page_text)

        for chunk_text in page_chunks:

            chunk_index += 1

            metadata = {
                "law_id": law_metadata["law_id"],
                "title": law_metadata["title"],
                "domain": law_metadata["domain"],
                "country": law_metadata["country"],
                "province": law_metadata["province"],
                "jurisdiction": law_metadata["jurisdiction"],
                "year": law_metadata["year"],
                "language": law_metadata["language"],
                "document_type": law_metadata["document_type"],
                "source_file": law_metadata["source_file"],
                "source_page": page_number
            }

            chunk = {
                "chunk_id": (
                    f"{law_metadata['law_id']}"
                    f"-p{page_number:04d}"
                    f"-c{chunk_index:05d}"
                ),
                "chunk_index": chunk_index,
                "text": chunk_text,
                "metadata": metadata,
                "char_count": len(chunk_text)
            }

            all_chunks.append(chunk)

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_chunks,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Chunking completed: {cleaned_file.name}")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Saved: {output_file}")

    return output_file
