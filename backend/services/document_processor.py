import os
import logging
from typing import Optional
import PyPDF2
from docx import Document
import pandas as pd
import openpyxl

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Clase para procesar diferentes tipos de documentos y extraer texto"""
    
    def __init__(self):
        self.supported_extensions = {
            '.pdf': self._extract_from_pdf,
            '.docx': self._extract_from_docx,
            '.doc': self._extract_from_doc,
            '.xlsx': self._extract_from_excel,
            '.xls': self._extract_from_excel
        }
    
    def extract_text(self, file_path: str, file_extension: str) -> Optional[str]:
        """
        Extrae texto de un documento basado en su extensión
        
        Args:
            file_path: Ruta al archivo
            file_extension: Extensión del archivo (ej: .pdf, .docx)
        
        Returns:
            str: Texto extraído del documento
        """
        try:
            if file_extension not in self.supported_extensions:
                logger.error(f"Extensión no soportada: {file_extension}")
                return None
            
            extractor = self.supported_extensions[file_extension]
            text = extractor(file_path)
            
            if text:
                logger.info(f"Texto extraído exitosamente de {file_path}")
                return text.strip()
            else:
                logger.warning(f"No se pudo extraer texto de {file_path}")
                return None
                
        except Exception as e:
            logger.error(f"Error extrayendo texto de {file_path}: {str(e)}")
            return None
    
    def _extract_from_pdf(self, file_path: str) -> Optional[str]:
        """Extrae texto de un archivo PDF"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
            
            return text
            
        except Exception as e:
            logger.error(f"Error procesando PDF {file_path}: {str(e)}")
            return None
    
    def _extract_from_docx(self, file_path: str) -> Optional[str]:
        """Extrae texto de un archivo DOCX"""
        try:
            doc = Document(file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # También extraer texto de tablas
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
            
            return text
            
        except Exception as e:
            logger.error(f"Error procesando DOCX {file_path}: {str(e)}")
            return None
    
    def _extract_from_doc(self, file_path: str) -> Optional[str]:
        """Extrae texto de un archivo DOC (formato antiguo)"""
        try:
            # Para archivos .doc antiguos, intentamos usar python-docx
            # Si falla, podríamos necesitar herramientas adicionales como antiword
            return self._extract_from_docx(file_path)
            
        except Exception as e:
            logger.error(f"Error procesando DOC {file_path}: {str(e)}")
            return None
    
    def _extract_from_excel(self, file_path: str) -> Optional[str]:
        """Extrae texto de archivos Excel"""
        try:
            text = ""
            
            # Intentar con openpyxl primero
            try:
                workbook = openpyxl.load_workbook(file_path, data_only=True)
                
                for sheet_name in workbook.sheetnames:
                    sheet = workbook[sheet_name]
                    text += f"Hoja: {sheet_name}\n"
                    
                    for row in sheet.iter_rows(values_only=True):
                        row_text = " ".join([str(cell) for cell in row if cell is not None])
                        if row_text.strip():
                            text += row_text + "\n"
                    text += "\n"
                    
            except Exception as e:
                logger.warning(f"Error con openpyxl, intentando con pandas: {str(e)}")
                
                # Fallback a pandas
                excel_file = pd.ExcelFile(file_path)
                
                for sheet_name in excel_file.sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    text += f"Hoja: {sheet_name}\n"
                    text += df.to_string() + "\n\n"
            
            return text
            
        except Exception as e:
            logger.error(f"Error procesando Excel {file_path}: {str(e)}")
            return None 