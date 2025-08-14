# Backend - Document Analysis API

API en Python para analizar documentos (PDF, Word, Excel) y extraer nombres de personas usando Machine Learning.

## Características

- **Procesamiento de documentos**: Soporte para PDF, Word (.doc, .docx) y Excel (.xls, .xlsx)
- **Extracción de nombres**: Identificación de nombres de personas usando spaCy y NLTK
- **API REST**: Endpoints para subir archivos y analizar texto
- **CORS habilitado**: Compatible con frontend React
- **Validación de archivos**: Límites de tamaño y tipos de archivo
- **Logging**: Registro detallado de operaciones

## Tecnologías

- **FastAPI**: Framework web moderno y rápido
- **spaCy**: Procesamiento de lenguaje natural
- **NLTK**: Natural Language Toolkit
- **PyPDF2**: Procesamiento de archivos PDF
- **python-docx**: Procesamiento de archivos Word
- **openpyxl/pandas**: Procesamiento de archivos Excel

## Instalación

### 1. Crear entorno virtual

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Descargar modelos de spaCy (opcional)

Para mejor rendimiento, descarga el modelo en español:

```bash
python -m spacy download es_core_news_sm
```

Si no está disponible, se usará el modelo en inglés como fallback.

### 4. Ejecutar la aplicación

```bash
python main.py
```

La API estará disponible en `http://localhost:8000`

## Endpoints

### GET /
Endpoint raíz para verificar que la API está funcionando.

### GET /health
Verifica el estado de salud de la API y sus servicios.

### POST /upload
Sube y analiza un documento para extraer nombres de personas.

**Parámetros:**
- `file`: Archivo a analizar (PDF, Word, Excel)

**Respuesta:**
```json
{
  "success": true,
  "message": "Análisis completado. Se encontraron 3 persona(s)",
  "persons": [
    {
      "name": "Juan Pérez",
      "confidence": 0.85,
      "context": "...Juan Pérez es el director del proyecto..."
    }
  ],
  "total_persons": 3
}
```

### POST /analyze-text
Analiza texto directamente para extraer nombres de personas.

**Parámetros:**
- `text`: Texto a analizar

## Estructura del Proyecto

```
backend/
├── main.py                 # Aplicación principal FastAPI
├── requirements.txt        # Dependencias Python
├── README.md              # Este archivo
├── models/
│   ├── __init__.py
│   └── response_models.py  # Modelos Pydantic
└── services/
    ├── __init__.py
    ├── document_processor.py  # Procesamiento de documentos
    └── name_extractor.py      # Extracción de nombres con ML
```

## Configuración

### Variables de entorno

Crea un archivo `.env` en el directorio raíz:

```env
# Configuración del servidor
HOST=0.0.0.0
PORT=8000

# Configuración de CORS
ALLOWED_ORIGINS=http://localhost:3000

# Configuración de logging
LOG_LEVEL=INFO
```

### Límites de archivo

- **Tamaño máximo**: 10MB
- **Formatos soportados**: PDF, DOC, DOCX, XLS, XLSX

## Desarrollo

### Ejecutar en modo desarrollo

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Documentación automática

Una vez ejecutada la aplicación, puedes acceder a:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Testing

Para ejecutar tests (cuando estén implementados):

```bash
pytest
```

## Troubleshooting

### Error: "No module named 'spacy'"
```bash
pip install spacy
python -m spacy download en_core_web_sm
```

### Error: "No module named 'nltk'"
```bash
pip install nltk
python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger'); nltk.download('maxent_ne_chunker'); nltk.download('words')"
```

### Error al procesar archivos PDF
Asegúrate de que PyPDF2 esté instalado correctamente:
```bash
pip install PyPDF2
```

### Error de CORS
Verifica que el frontend esté ejecutándose en `http://localhost:3000` o ajusta la configuración de CORS en `main.py`.

## Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles. 