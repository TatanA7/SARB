from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
import tempfile
from typing import List, Dict, Any
import logging


from services.document_processor import DocumentProcessor
from services.name_extractor import NameExtractor
from models.response_models import Person, AnalysisResponse

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Document Analysis API",
    description="API para analizar documentos y extraer nombres de personas usando ML",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend React
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar servicios
document_processor = DocumentProcessor()
name_extractor = NameExtractor()

@app.get("/")
async def root():
    """Endpoint raíz para verificar que la API está funcionando"""
    return {
        "message": "Document Analysis API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Endpoint de salud para verificar el estado de la API"""
    return {
        "status": "healthy",
        "services": {
            "document_processor": "ready",
            "name_extractor": "ready"
        }
    }

@app.post("/upload", response_model=AnalysisResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Sube y analiza un documento para extraer nombres de personas
    
    Args:
        file: Archivo a analizar (PDF, Word, Excel)
    
    Returns:
        AnalysisResponse: Resultado del análisis con nombres encontrados
    """
    try:
        # Validar tipo de archivo
        allowed_extensions = ['.pdf', '.docx', '.doc', '.xlsx', '.xls']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Tipo de archivo no soportado. Formatos permitidos: {', '.join(allowed_extensions)}"
            )
        
        # Validar tamaño del archivo (máximo 10MB)
        if file.size > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="El archivo es demasiado grande. Máximo 10MB permitido."
            )
        
        logger.info(f"Procesando archivo: {file.filename}")
        
        # Guardar archivo temporalmente
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Extraer texto del documento
            text_content = document_processor.extract_text(temp_file_path, file_extension)
            
            if not text_content or len(text_content.strip()) == 0:
                return AnalysisResponse(
                    success=True,
                    message="No se pudo extraer texto del documento",
                    persons=[],
                    total_persons=0
                )
            
            # Extraer nombres de personas
            persons = name_extractor.extract_names(text_content)
            
            logger.info(f"Encontrados {len(persons)} nombres en el documento")
            
            return AnalysisResponse(
                success=True,
                message=f"Análisis completado. Se encontraron {len(persons)} persona(s)",
                persons=persons,
                total_persons=len(persons)
            )
            
        finally:
            # Limpiar archivo temporal
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error procesando archivo: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error interno del servidor: {str(e)}"
        )

from pydantic import BaseModel

class TextRequest(BaseModel):
    text: str

@app.post("/analyze-text")
async def analyze_text(request: TextRequest):
    """
    Analiza texto directamente para extraer nombres de personas
    
    Args:
        text: Texto a analizar
    
    Returns:
        AnalysisResponse: Resultado del análisis
    """
    try:
        if not request.text or len(request.text.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="El texto no puede estar vacío"
            )
        
        persons = name_extractor.extract_names(request.text)
        
        return AnalysisResponse(
            success=True,
            message=f"Análisis completado. Se encontraron {len(persons)} persona(s)",
            persons=persons,
            total_persons=len(persons)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analizando texto: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error interno del servidor: {str(e)}"
        )

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    ) 