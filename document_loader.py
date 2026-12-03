from pathlib import Path
from pypdf import PdfReader
from pypdf.errors import PdfReadError

def extract_text_from_pdf(pdf_file, source_name=None):

    try:
        # Read PDF
        reader = PdfReader(pdf_file, strict=False)

        # Check password protection
        if reader.is_encrypted:
            raise ValueError(
                f"{source_name or 'PDF'} is password protected."
            )

        source = source_name or Path(pdf_file.name).name

        extracted_pages = []

        # Extract text page by page
        for page_number, page in enumerate(reader.pages, start=1):

            try:
                text = page.extract_text()

                if text and text.strip():

                    extracted_pages.append({
                        "text": text,
                        "page": page_number,
                        "source": source
                    })

            except Exception as e:
                print(
                    f"Warning: Could not extract page "
                    f"{page_number} from {source}: {e}"
                )

        # Check whether any text was extracted
        if not extracted_pages:
            raise ValueError(
                f"No extractable text found in {source}. "
                "The PDF may be scanned or empty."
            )

        return extracted_pages

    except PdfReadError as e:
        raise ValueError(
            f"Unable to read PDF {source_name}: {e}"
        ) from e

    except ValueError:
        raise

    except Exception as e:
        raise ValueError(
            f"Error processing PDF {source_name}: {e}"
        ) from e