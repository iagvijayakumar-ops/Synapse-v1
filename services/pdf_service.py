import io
import logging
import pdfplumber
from fastapi import HTTPException

logger = logging.getLogger("synapse.pdf")

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts text from an in-memory PDF file bytes using pdfplumber safely.
    Handles temporary byte buffer without leaving stray disk files.
    """
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded PDF file is empty.")

    try:
        text_content = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            if not pdf.pages:
                raise HTTPException(status_code=400, detail="The PDF file contains no pages.")
            for page_num, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
        
        full_text = "\n".join(text_content).strip()
        
        if not full_text:
            raise HTTPException(
                status_code=400,
                detail="No readable text could be extracted from the PDF (file may be scanned/image-only or corrupted)."
            )
            
        return full_text
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to parse PDF: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to process PDF: {str(e)}")
