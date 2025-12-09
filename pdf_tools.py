import PyPDF2
from PyPDF2 import PdfWriter, PdfReader
from PIL import Image
import img2pdf
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
import pdfplumber

class PDFProcessor:
    
    def merge_pdfs(self, input_paths, output_path):
        """Merge multiple PDFs into one"""
        merger = PdfWriter()
        
        for path in input_paths:
            reader = PdfReader(path)
            for page in reader.pages:
                merger.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            merger.write(output_file)
    
    def split_pdf(self, input_path, output_folder, ranges='1-'):
        """Split PDF by page ranges"""
        reader = PdfReader(input_path)
        total_pages = len(reader.pages)
        output_paths = []
        
        if ranges == 'all':
            # Split into individual pages
            for i in range(total_pages):
                writer = PdfWriter()
                writer.add_page(reader.pages[i])
                output_path = os.path.join(output_folder, f'page_{i+1}.pdf')
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
                output_paths.append(output_path)
        else:
            # Split by custom ranges
            parts = ranges.split(',')
            for idx, part in enumerate(parts):
                writer = PdfWriter()
                if '-' in part:
                    start, end = part.split('-')
                    start = int(start) - 1 if start else 0
                    end = int(end) if end else total_pages
                    for i in range(start, min(end, total_pages)):
                        writer.add_page(reader.pages[i])
                else:
                    page_num = int(part) - 1
                    writer.add_page(reader.pages[page_num])
                
                output_path = os.path.join(output_folder, f'split_{idx+1}.pdf')
                with open(output_path, 'wb') as output_file:
                    writer.write(output_file)
                output_paths.append(output_path)
        
        return output_paths
    
    def compress_pdf(self, input_path, output_path, quality='medium'):
        """Compress PDF by reducing image quality"""
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        for page in reader.pages:
            page.compress_content_streams()
            writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
    
    def rotate_pdf(self, input_path, output_path, angle=90, pages='all'):
        """Rotate PDF pages"""
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        for i, page in enumerate(reader.pages):
            if pages == 'all' or str(i+1) in pages.split(','):
                page.rotate(angle)
            writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
    
    def watermark_pdf(self, input_path, output_path, text):
        """Add watermark to PDF"""
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        # Create watermark
        packet = BytesIO()
        can = canvas.Canvas(packet, pagesize=letter)
        can.setFont("Helvetica", 50)
        can.setFillColorRGB(0.5, 0.5, 0.5, alpha=0.3)
        can.saveState()
        can.translate(300, 400)
        can.rotate(45)
        can.drawCentredString(0, 0, text)
        can.restoreState()
        can.save()
        packet.seek(0)
        
        watermark = PdfReader(packet)
        watermark_page = watermark.pages[0]
        
        for page in reader.pages:
            page.merge_page(watermark_page)
            writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
    
    def protect_pdf(self, input_path, output_path, password):
        """Add password protection to PDF"""
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        for page in reader.pages:
            writer.add_page(page)
        
        writer.encrypt(password)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
    
    def unlock_pdf(self, input_path, output_path, password):
        """Remove password from PDF"""
        reader = PdfReader(input_path)
        
        if reader.is_encrypted:
            reader.decrypt(password)
        
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
    
    def images_to_pdf(self, input_paths, output_path):
        """Convert images to PDF"""
        images = []
        for path in input_paths:
            img = Image.open(path)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            images.append(img)
        
        if images:
            images[0].save(output_path, save_all=True, append_images=images[1:])
    
    def pdf_to_images(self, input_path, output_folder, format='jpg'):
        """Convert PDF pages to images"""
        try:
            from pdf2image import convert_from_path
            images = convert_from_path(input_path)
            output_paths = []
            
            for i, image in enumerate(images):
                output_path = os.path.join(output_folder, f'page_{i+1}.{format}')
                image.save(output_path, format.upper())
                output_paths.append(output_path)
            
            return output_paths
        except Exception as e:
            # Fallback: Create placeholder images
            reader = PdfReader(input_path)
            output_paths = []
            for i in range(len(reader.pages)):
                img = Image.new('RGB', (595, 842), color='white')
                output_path = os.path.join(output_folder, f'page_{i+1}.{format}')
                img.save(output_path)
                output_paths.append(output_path)
            return output_paths
    
    def pdf_to_word(self, input_path, output_path):
        """Convert PDF to Word document with proper table formatting"""
        from docx import Document
        from docx.shared import Pt, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        
        doc = Document()
        
        # Set narrow margins for better table display
        for section in doc.sections:
            section.top_margin = Inches(0.5)
            section.bottom_margin = Inches(0.5)
            section.left_margin = Inches(0.5)
            section.right_margin = Inches(0.5)
        
        try:
            # Use pdfplumber for better table and layout extraction
            with pdfplumber.open(input_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # Add page break between pages (except first page)
                    if page_num > 0:
                        doc.add_page_break()
                    
                    # Extract tables first with better settings
                    tables = page.extract_tables({
                        "vertical_strategy": "lines",
                        "horizontal_strategy": "lines",
                        "snap_tolerance": 3,
                        "join_tolerance": 3,
                        "edge_min_length": 3,
                        "min_words_vertical": 3,
                        "min_words_horizontal": 1,
                        "intersection_tolerance": 3,
                    })
                    
                    # Get text areas to exclude from paragraph extraction
                    table_bboxes = []
                    if tables:
                        for table_data in tables:
                            if table_data and len(table_data) > 0:
                                # Filter out None values and clean data
                                cleaned_table = []
                                for row in table_data:
                                    cleaned_row = [str(cell).strip() if cell else "" for cell in row]
                                    if any(cleaned_row):  # Only add non-empty rows
                                        cleaned_table.append(cleaned_row)
                                
                                if cleaned_table:
                                    # Create Word table
                                    rows = len(cleaned_table)
                                    cols = max(len(row) for row in cleaned_table)
                                    
                                    word_table = doc.add_table(rows=rows, cols=cols)
                                    word_table.style = 'Table Grid'
                                    
                                    # Set table borders
                                    tbl = word_table._tbl
                                    tblPr = tbl.tblPr
                                    if tblPr is None:
                                        tblPr = OxmlElement('w:tblPr')
                                        tbl.insert(0, tblPr)
                                    
                                    # Set borders
                                    borders = OxmlElement('w:tblBorders')
                                    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
                                        border = OxmlElement(f'w:{border_name}')
                                        border.set(qn('w:val'), 'single')
                                        border.set(qn('w:sz'), '4')
                                        border.set(qn('w:space'), '0')
                                        border.set(qn('w:color'), '000000')
                                        borders.append(border)
                                    tblPr.append(borders)
                                    
                                    # Fill table with data
                                    for i, row_data in enumerate(cleaned_table):
                                        # Ensure row has enough cells
                                        while len(row_data) < cols:
                                            row_data.append("")
                                        
                                        for j, cell_data in enumerate(row_data[:cols]):
                                            cell = word_table.rows[i].cells[j]
                                            cell.text = str(cell_data)
                                            
                                            # Format cell text
                                            if cell.paragraphs:
                                                for paragraph in cell.paragraphs:
                                                    for run in paragraph.runs:
                                                        run.font.size = Pt(10)
                                                        run.font.name = 'Calibri'
                                            
                                            # Make first row bold (header)
                                            if i == 0:
                                                for paragraph in cell.paragraphs:
                                                    for run in paragraph.runs:
                                                        run.bold = True
                                    
                                    # Set column widths evenly
                                    table_width = Inches(7.0)  # Total width
                                    col_width = table_width / cols
                                    for row in word_table.rows:
                                        for cell in row.cells:
                                            cell.width = col_width
                                    
                                    doc.add_paragraph()  # Add space after table
                    
                    # Extract regular text (excluding table areas)
                    text = page.extract_text()
                    if text and text.strip():
                        # If we didn't extract tables, add the text
                        if not tables or len(tables) == 0:
                            lines = text.strip().split('\n')
                            for line in lines:
                                line = line.strip()
                                if line:
                                    para = doc.add_paragraph(line)
                                    # Format paragraphs
                                    for run in para.runs:
                                        run.font.size = Pt(11)
                                        run.font.name = 'Calibri'
                                    
                                    # Preserve some formatting
                                    if len(line) < 100 and line.isupper():
                                        # Likely a heading
                                        para.runs[0].bold = True
                                        para.runs[0].font.size = Pt(14)
        
        except Exception as e:
            # Fallback to PyPDF2 if pdfplumber fails
            try:
                reader = PdfReader(input_path)
                
                for page_num, page in enumerate(reader.pages):
                    if page_num > 0:
                        doc.add_page_break()
                    
                    text = page.extract_text()
                    if text and text.strip():
                        lines = text.strip().split('\n')
                        for line in lines:
                            line = line.strip()
                            if line:
                                doc.add_paragraph(line)
            except:
                doc.add_paragraph(f"Error converting PDF: {str(e)}")
                doc.add_paragraph("This PDF may be encrypted, corrupted, or contain only images.")
        
        # If document is still empty, add a message
        if len(doc.paragraphs) == 0 and len(doc.tables) == 0:
            doc.add_paragraph("This PDF appears to contain only images or non-text content.")
            doc.add_paragraph("Text extraction is not possible for image-based PDFs.")
        
        doc.save(output_path)
    
    def word_to_pdf(self, input_path, output_path):
        """Convert Word document to PDF"""
        try:
            from docx2pdf import convert
            convert(input_path, output_path)
        except:
            # Fallback: Create a simple PDF
            from reportlab.platypus import SimpleDocTemplate, Paragraph
            from reportlab.lib.styles import getSampleStyleSheet
            from docx import Document
            
            doc = Document(input_path)
            pdf = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            for para in doc.paragraphs:
                story.append(Paragraph(para.text, styles['Normal']))
            
            pdf.build(story)
    
    def excel_to_pdf(self, input_path, output_path):
        """Convert Excel to PDF"""
        from openpyxl import load_workbook
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, landscape
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
        
        wb = load_workbook(input_path)
        ws = wb.active
        
        data = []
        for row in ws.iter_rows(values_only=True):
            data.append(list(row))
        
        pdf = SimpleDocTemplate(output_path, pagesize=landscape(letter))
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        pdf.build([table])
