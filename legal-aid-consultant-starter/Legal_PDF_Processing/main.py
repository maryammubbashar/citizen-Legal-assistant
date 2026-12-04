import json
from pathlib import Path

from pipeline.extract import extract_pdf
from pipeline.clean import clean_file
from pipeline.validate import validate_document
from pipeline.chunk import chunk_file


# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Input and output directories
INPUT_DIR = BASE_DIR / "input_pdfs"
OUTPUT_DIR = BASE_DIR / "output"

EXTRACTED_DIR = OUTPUT_DIR / "extracted_text"
CLEANED_DIR = OUTPUT_DIR / "cleaned_text"
CHUNKS_DIR = OUTPUT_DIR / "chunks_json"

# Configuration file
CONFIG_FILE = BASE_DIR / "config" / "laws.json"


def load_laws():

    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        config = json.load(file)

    return config["laws"]


def create_output_directories():

    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)


def run_pipeline():

    print("\n===================================")
    print(" LEGAL PDF PROCESSING PIPELINE")
    print("===================================\n")

    laws = load_laws()

    create_output_directories()

    successful = 0
    failed = 0

    for index, law in enumerate(laws, start=1):

        print("\n-----------------------------------")
        print(f"Processing document {index}/{len(laws)}")
        print(f"Title: {law['title']}")
        print(f"Domain: {law['domain']}")
        print("-----------------------------------")

        try:

            # Step 1: Locate original PDF
            pdf_path = INPUT_DIR / law["source_file"]

            if not pdf_path.exists():
                raise FileNotFoundError(
                    f"PDF not found: {pdf_path}"
                )

            # Step 2: Extract text
            extracted_file = extract_pdf(
                pdf_path,
                EXTRACTED_DIR
            )

            # Step 3: Clean extracted text
            cleaned_file = clean_file(
                extracted_file,
                CLEANED_DIR
            )

            # Step 4: Validate document
            is_valid, messages = validate_document(
                pdf_path,
                extracted_file,
                cleaned_file
            )

            for message in messages:
                print(message)

            if not is_valid:
                raise ValueError(
                    "Document validation failed: "
                    + "; ".join(messages)
                )

            # Step 5: Generate chunks and metadata
            chunk_file(
                cleaned_file,
                CHUNKS_DIR,
                law
            )

            successful += 1

            print(f"\nSUCCESS: {law['title']}")

        except Exception as error:

            failed += 1

            print(f"\nFAILED: {law['title']}")
            print(f"Reason: {error}")

            continue

    # Final summary
    print("\n===================================")
    print(" PIPELINE EXECUTION SUMMARY")
    print("===================================")

    print(f"Total documents: {len(laws)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")

    print("\nGenerated output folders:")

    print(f"Extracted: {EXTRACTED_DIR}")
    print(f"Cleaned:   {CLEANED_DIR}")
    print(f"Chunks:    {CHUNKS_DIR}")

    print("\nPipeline execution completed.")


if __name__ == "__main__":
    run_pipeline()
