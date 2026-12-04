import re
import unicodedata
from pathlib import Path


def clean_page_text(text):
    """
    Clean extracted text without removing
    legal sections, headings or subsection numbers.
    """

    # Normalize Unicode characters
    text = unicodedata.normalize("NFC", text)

    # Remove null and unwanted control characters
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)

    # Fix words broken by line-end hyphens
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove extra spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces at the beginning of lines
    text = re.sub(r"(?m)^[ \t]+", "", text)

    # Reduce excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def clean_file(input_file, output_dir):
    """
    Clean an extracted text file.

    Output:
        output/cleaned_text/original_filename.txt
    """

    input_file = Path(input_file)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / input_file.name

    raw_text = input_file.read_text(
        encoding="utf-8"
    )

    # Separate pages using their markers
    page_pattern = r"--- PAGE (\d+) ---"

    matches = list(re.finditer(page_pattern, raw_text))

    if not matches:
        raise ValueError(
            f"No page markers found in {input_file.name}"
        )

    cleaned_pages = []

    for index, match in enumerate(matches):

        page_number = match.group(1)

        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(raw_text)
        )

        page_text = raw_text[start:end]

        cleaned_text = clean_page_text(page_text)

        cleaned_pages.append(
            f"--- PAGE {page_number} ---\n\n{cleaned_text}"
        )

    final_text = "\n\n".join(cleaned_pages)

    output_file.write_text(
        final_text,
        encoding="utf-8"
    )

    print(f"Cleaning completed: {input_file.name}")
    print(f"Saved: {output_file}")

    return output_file
