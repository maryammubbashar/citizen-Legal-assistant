import pymupdf
from pathlib import Path


def extract_pdf(pdf_path, output_dir):
    """
    Extract text from a PDF page by page.

    Output:
        output/extracted_text/original_filename.txt
    """

    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{pdf_path.stem}.txt"

    extracted_pages = []

    try:
        with pymupdf.open(pdf_path) as pdf:

            print(f"\nExtracting: {pdf_path.name}")

            for page_number, page in enumerate(pdf, start=1):

                text = page.get_text("text", sort=True)

                extracted_pages.append(
                    f"\n\n--- PAGE {page_number} ---\n\n{text}"
                )

            total_pages = len(pdf)

        final_text = "".join(extracted_pages)

        output_file.write_text(
            final_text,
            encoding="utf-8"
        )

        print(f"Extraction completed: {pdf_path.name}")
        print(f"Total pages: {total_pages}")
        print(f"Saved: {output_file}")

        if len(final_text.strip()) < 100:
            print(
                "WARNING: Very little text extracted. "
                "This PDF may require OCR."
            )

        return output_file

    except Exception as error:

        print(f"Extraction failed: {pdf_path.name}")
        print(f"Error: {error}")

        raise
