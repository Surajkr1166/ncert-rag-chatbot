from pypdf import PdfWriter
import os

PDF_DIR = "pdfs"

def merge(output_name, input_files):
    writer = PdfWriter()
    for f in input_files:
        writer.append(os.path.join(PDF_DIR, f))
    writer.write(os.path.join(PDF_DIR, output_name))
    writer.close()
    print(f"✓ Created {output_name}")

merge("NCERT-Class-11-Geography-Complete.pdf", [
    "NCERT-Class-11-Geography-Part-1.pdf",
    "NCERT-Class-11-Geography-Part-2-1.pdf"
])

merge("NCERT-Class-12-Economics-Complete.pdf", [
    "NCERT-Class-12-Economics-Part-1.pdf",
    "NCERT-Class-12-Economics-Part-2.pdf"
])

merge("NCERT-Class-12-History-Complete.pdf", [
    "NCERT-Class-12-History-Part-1 (1).pdf",
    "NCERT-Class-12-History-Part-2.pdf",
    "NCERT-Class-12-History-Part-3.pdf"
])

merge("NCERT-Class-12-Political-Science-Complete.pdf", [
    "NCERT-Class-12-Political-Science-Part-1.pdf",
    "NCERT-Class-12-Political-Science-Part-2.pdf"
])

old_files = [
    "NCERT-Class-11-Geography-Part-1.pdf",
    "NCERT-Class-11-Geography-Part-2-1.pdf",
    "NCERT-Class-12-Economics-Part-1.pdf",
    "NCERT-Class-12-Economics-Part-2.pdf",
    "NCERT-Class-12-History-Part-1 (1).pdf",
    "NCERT-Class-12-History-Part-2.pdf",
    "NCERT-Class-12-History-Part-3.pdf",
    "NCERT-Class-12-Political-Science-Part-1.pdf",
    "NCERT-Class-12-Political-Science-Part-2.pdf"
]
for f in old_files:
    path = os.path.join(PDF_DIR, f)
    if os.path.exists(path):
        os.remove(path)
        print(f"✗ Removed {f}")