"""
Document Service
----------------
Creates a formatted Microsoft Word document.
"""

import os
from datetime import datetime

from docx import Document
from docx.shared import Pt

from app.utils.constants import OUTPUT_FOLDER


def create_document(content: str):
    """
    Creates a formatted Word document.

    Returns:
        filename, filepath
    """

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    filename = f"document_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"

    filepath = os.path.join(
        OUTPUT_FOLDER,
        filename
    )

    doc = Document()

    title = doc.add_heading(
        "AI Generated Business Document",
        level=1
    )

    title.style.font.size = Pt(20)

    for line in content.split("\n"):

        line = line.strip()

        if not line:
            continue

        if line.startswith("# "):
            doc.add_heading(line[2:], level=1)

        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)

        elif line.startswith("- "):
            doc.add_paragraph(
                line[2:],
                style="List Bullet"
            )

        else:
            doc.add_paragraph(line)

    doc.save(filepath)

    return filename, filepath