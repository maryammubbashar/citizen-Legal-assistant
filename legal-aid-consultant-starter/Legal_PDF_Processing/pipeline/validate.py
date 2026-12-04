import re
from pathlib import Path


def validate_document(pdf_path, extracted_file, cleaned_file):
    """
    Validate source PDF, extracted text and cleaned text.
    """

    pdf_path = Path(pdf_path)
    extracted_file = Path(extracted_file)
    cleaned_file = Path(cleaned_file)

    errors = []

    # Check original PDF
    if not pdf_path.exists():
        errors.append("Original PDF is missing.")

    # Check extracted file
    if not extracted_file.exists():
        errors.append("Extracted text file is missing.")

    # Check cleaned file
    if not cleaned_file.exists():
        errors.append("Cleaned text file is missing.")

    if errors:
        return False, errors

    extracted_text = extracted_file.read_text(
        encoding="utf-8"
    )

    cleaned_text = cleaned_file.read_text(
        encoding="utf-8"
    )

    # Check empty extracted text
    if len(extracted_text.strip()) < 100:
        errors.append("Extracted text is empty or too short.")

    # Check empty cleaned text
    if len(cleaned_text.strip()) < 100:
        errors.append("Cleaned text is empty or too short.")

    # Check page markers
    pages = re.findall(
        r"--- PAGE (\d+) ---",
        cleaned_text
    )

    if not pages:
        errors.append("Page markers are missing.")

    # Check duplicate page numbers
    if len(pages) != len(set(pages)):
        errors.append("Duplicate page markers found.")

    # Check whether cleaned text contains actual content
    content = re.sub(
        r"--- PAGE \d+ ---",
        "",
        cleaned_text
    ).strip()

    if len(content) < 100:
        errors.append("Insufficient legal text after cleaning.")

    if errors:
        return False, errors

    return True, [
        f"Validation successful. Pages detected: {len(pages)}",
        f"Extracted characters: {len(extracted_text)}",
        f"Cleaned characters: {len(cleaned_text)}"
    ]
