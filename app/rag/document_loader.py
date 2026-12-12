from pathlib import Path
import logging

from pypdf import PdfReader
from docx import Document as WordDocument
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {
    ".txt",
    ".md",
    ".pdf",
    ".docx",
}


def infer_city(file_path: Path, base_dir: Path):
    if file_path.parent != base_dir:
        return file_path.parent.name.replace("_", " ").title()

    stem = file_path.stem.lower()

    generic_names = {
        "destination_data_pack",
        "destination_guides",
        "travel_guides",
        "all_destinations",
    }

    if stem in generic_names:
        return None

    if stem.endswith("_guide"):
        stem = stem[:-6]

    return stem.replace("_", "").title()

def load_text_file(file_path: Path):

    return file_path.read_text(
        encoding = "utf-8-sig"
    )


def load_pdf_file(file_path: Path):

    reader = PdfReader(str(file_path))

    pages = []

    for page_number, page in enumerate(
        reader.pages,
        start = 1
    ):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "content": text,
                "page": page_number
            })

        return pages

def load_docx_file(file_path: Path):
    """Extract text from a DOCX document."""

    doc = WordDocument(str(file_path))

    paragraphs = [
        paragraph.text
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(paragraphs)


def load_documents(data_dir: str | Path):
    """
    Load all supported destination documents.

    Returns:
        List[Document]: Standardized LangChain documents.
    """

    data_dir = Path(data_dir).resolve()

    if not data_dir.exists():
        raise FileNotFoundError(
            f"Destination directory not found: {data_dir}"
        )

    if not data_dir.is_dir():
        raise NotADirectoryError(
            f"Expected a directory: {data_dir}"
        )

    documents = []

    files = sorted(
        path
        for path in data_dir.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    for file_path in files:

        logger.info("Loading document: %s", file_path.name)

        try:
            extension = file_path.suffix.lower()

            # PDF: create one Document per page
            if extension == ".pdf":

                pages = load_pdf_file(file_path)

                for page in pages:
                    metadata = {
                        "source": str(
                            file_path.relative_to(data_dir)
                        ),
                        "file_type": extension[1:],
                        "page": page["page"],
                    }

                    city = infer_city(file_path, data_dir)

                    if city:
                        metadata["city"] = city

                    documents.append(
                        Document(
                            page_content=page["content"],
                            metadata=metadata,
                        )
                    )

            # DOCX: extract paragraphs
            elif extension == ".docx":

                content = load_docx_file(file_path)

                if content.strip():
                    metadata = {
                        "source": str(
                            file_path.relative_to(data_dir)
                        ),
                        "file_type": "docx",
                    }

                    city = infer_city(file_path, data_dir)

                    if city:
                        metadata["city"] = city

                    documents.append(
                        Document(
                            page_content=content,
                            metadata=metadata,
                        )
                    )

            # TXT and Markdown
            else:

                content = load_text_file(file_path)

                if content.strip():
                    metadata = {
                        "source": str(
                            file_path.relative_to(data_dir)
                        ),
                        "file_type": extension[1:],
                    }

                    city = infer_city(file_path, data_dir)

                    if city:
                        metadata["city"] = city

                    documents.append(
                        Document(
                            page_content=content,
                            metadata=metadata,
                        )
                    )

        except Exception as error:
            logger.exception(
                "Failed to load document: %s",
                file_path
            )

            raise RuntimeError(
                f"Unable to load {file_path.name}: {error}"
            ) from error

    logger.info(
        "Successfully loaded %d document records",
        len(documents)
    )

    return documents
