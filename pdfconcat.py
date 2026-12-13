import os
from PyPDF2 import PdfMerger

def merge_pdfs_in_directory(directory="."):
    # Získání seznamu všech PDF souborů v adresáři
    pdf_files = [f for f in os.listdir(directory) if f.lower().endswith('.pdf')]
    
    # Seřazení souborů podle abecedy
    pdf_files.sort()

    # Inicializace PdfMerger
    merger = PdfMerger()

    # Přidání každého PDF do mergeru
    for pdf in pdf_files:
        pdf_path = os.path.join(directory, pdf)
        merger.append(pdf_path)

    # Název výstupního souboru bude stejný jako název adresáře
    output_file = os.path.basename(os.path.abspath(directory)) + ".pdf"
    output_path = os.path.join(os.path.abspath(os.path.join(directory, "..")), output_file)

    # Uložení výsledného PDF
    merger.write(output_path)
    merger.close()

    print(f"Všechna PDF byla spojena do souboru: {output_path}")

# Použití funkce
if __name__ == "__main__":
    merge_pdfs_in_directory()
