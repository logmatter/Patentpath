import markdown2
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import re

def to_markdown_file(md_text: str, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(md_text)

def to_pdf_simple(md_text: str, path: str):
    # Minimal PDF renderer: converts MD to plain text paragraphs
    text = markdown2.markdown(md_text)
    plain = re.sub('<[^<]+?>', '', text)
    c = canvas.Canvas(path, pagesize=LETTER)
    width, height = LETTER
    x, y = inch, height - inch
    for line in plain.splitlines():
        if y < inch:
            c.showPage(); y = height - inch
        c.drawString(x, y, line[:120])
        y -= 12
    c.save()
