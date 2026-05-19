import os
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("PyMuPDF belum terinstall. Silakan install dengan:")
    print("pip install PyMuPDF")
    sys.exit(1)


def replace_text_in_pdf(input_path, output_path, old_text, new_text):
    """
    Mengganti teks di semua halaman PDF
    
    Args:
        input_path: Path ke file PDF input
        output_path: Path ke file PDF output
        old_text: Teks yang akan diganti
        new_text: Teks pengganti
    
    Returns:
        tuple: (jumlah halaman yang diproses, jumlah penggantian)
    """
    try:
        doc = fitz.open(input_path)
        total_replacements = 0
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Cari dan ganti teks
            replacements = page.search_for(old_text)
            
            if replacements:
                total_replacements += len(replacements)
                
                # Ganti setiap instance yang ditemukan
                for rect in replacements:
                    # Hapus teks lama dengan menggambar kotak putih
                    page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
                    
                    # Tambahkan teks baru dengan Arial Bold ukuran 12
                    page.insert_text(
                        rect.top_left,
                        new_text,
                        fontname="hebo",  # Helvetica Bold (setara Arial Bold)
                        fontsize=12,
                        color=(0, 0, 0)
                    )
        
        # Simpan PDF yang sudah dimodifikasi
        doc.save(output_path)
        doc.close()
        
        return len(doc), total_replacements
        
    except Exception as e:
        print(f"Error saat memproses {input_path}: {str(e)}")
        return 0, 0


def process_multiple_pdfs(input_folder, output_folder, old_text, new_text):
    """
    Proses semua file PDF di folder input
    
    Args:
        input_folder: Folder berisi file PDF input
        output_folder: Folder untuk menyimpan file PDF output
        old_text: Teks yang akan diganti
        new_text: Teks pengganti
    """
    # Buat folder output jika belum ada
    os.makedirs(output_folder, exist_ok=True)
    
    # Dapatkan semua file PDF di folder input
    pdf_files = list(Path(input_folder).glob("*.pdf"))
    
    if not pdf_files:
        print(f"Tidak ada file PDF ditemukan di folder: {input_folder}")
        return
    
    print(f"Ditemukan {len(pdf_files)} file PDF")
    print(f"Mengganti '{old_text}' dengan '{new_text}'")
    print("-" * 60)
    
    total_files = 0
    total_pages = 0
    total_replacements = 0
    
    for pdf_file in pdf_files:
        input_path = str(pdf_file)
        output_path = os.path.join(output_folder, pdf_file.name)
        
        print(f"\nMemproses: {pdf_file.name}")
        
        pages, replacements = replace_text_in_pdf(
            input_path, output_path, old_text, new_text
        )
        
        if pages > 0:
            total_files += 1
            total_pages += pages
            total_replacements += replacements
            print(f"  ✓ Selesai: {pages} halaman, {replacements} penggantian")
        else:
            print(f"  ✗ Gagal memproses file")
    
    print("\n" + "=" * 60)
    print("RINGKASAN:")
    print(f"  File diproses: {total_files}")
    print(f"  Total halaman: {total_pages}")
    print(f"  Total penggantian: {total_replacements}")
    print(f"  File disimpan di: {output_folder}")
    print("=" * 60)


def main():
    """Fungsi utama"""
    
    # Konfigurasi
    OLD_TEXT = "LISA MITRA MANDIRI Jl. Bendul Merisi IX-1A Surabaya 60239 +62 31 843 7854"
    NEW_TEXT = "QUANTUM HRM INTERNASIONAL Jl. Sidosermo 1 No. 10, Surabaya 60239 +62 31 843 6700"
    
    # Opsi 1: Proses satu file
    # input_file = "input.pdf"
    # output_file = "output.pdf"
    # replace_text_in_pdf(input_file, output_file, OLD_TEXT, NEW_TEXT)
    
    # Opsi 2: Proses banyak file dari folder
    INPUT_FOLDER = "pdf_input"    # Folder berisi file PDF yang akan diproses
    OUTPUT_FOLDER = "pdf_output"  # Folder untuk hasil
    
    # Buat folder input jika belum ada
    if not os.path.exists(INPUT_FOLDER):
        os.makedirs(INPUT_FOLDER)
        print(f"Folder '{INPUT_FOLDER}' telah dibuat.")
        print(f"Silakan letakkan file PDF Anda di folder '{INPUT_FOLDER}' dan jalankan script lagi.")
        return
    
    # Proses semua PDF
    process_multiple_pdfs(INPUT_FOLDER, OUTPUT_FOLDER, OLD_TEXT, NEW_TEXT)


if __name__ == "__main__":
    main()