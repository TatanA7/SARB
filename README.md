# 📄 Analizador de Documentos con ML

Sistema completo para analizar documentos (PDF, Word, Excel) y extraer nombres de personas usando Machine Learning.

## 🚀 Características

- **Frontend React**: Interfaz moderna y responsiva para subir archivos
- **Backend Python**: API REST con FastAPI para procesamiento de documentos
- **Machine Learning**: Extracción de nombres usando spaCy y NLTK
- **Soporte múltiple**: PDF, Word (.doc, .docx), Excel (.xls, .xlsx)
- **Análisis inteligente**: Identificación de nombres con niveles de confianza
- **Contexto**: Muestra el contexto donde aparece cada nombre

## 🏗️ Arquitectura

```
Finance/
├── frontend/          # Aplicación React
│   ├── src/
│   │   ├── components/
│   │   │   ├── FileUploader.tsx
│   │   │   └── ResultsDisplay.tsx
│   │   ├── App.tsx
│   │   └── App.css
│   └── package.json
└── backend/           # API Python
    ├── main.py
    ├── requirements.txt
    ├── models/
    │   └── response_models.py
    └── services/
        ├── document_processor.py
        └── name_extractor.py
```

## 🛠️ Tecnologías

### Frontend
- **React 19** con TypeScript
- **CSS moderno** con gradientes y animaciones
- **Drag & Drop** para subida de archivos
- **Responsive design**

### Backend
- **FastAPI** - Framework web moderno
- **spaCy** - Procesamiento de lenguaje natural
- **NLTK** - Natural Language Toolkit
- **PyPDF2** - Procesamiento de PDFs
- **python-docx** - Procesamiento de Word
- **openpyxl/pandas** - Procesamiento de Excel

## 📦 Instalación

### Prerrequisitos
- Node.js 18+ y npm
- Python 3.8+
- Git

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd Finance
```

### 2. Configurar Frontend
```bash
cd frontend
npm install
```

### 3. Configurar Backend
```bash
cd ../backend

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Descargar modelos de spaCy (opcional)
python -m spacy download es_core_news_sm
```

## 🚀 Ejecución

### 1. Iniciar Backend
```bash
cd backend
source venv/bin/activate  # En Windows: venv\Scripts\activate
python main.py
```

El backend estará disponible en: `http://localhost:8000`

### 2. Iniciar Frontend
```bash
cd frontend
npm start
```

El frontend estará disponible en: `http://localhost:3000`

## 📖 Uso

1. **Abrir la aplicación**: Ve a `http://localhost:3000`
2. **Subir archivo**: Arrastra un archivo PDF, Word o Excel al área de subida
3. **Analizar**: Haz clic en "Analizar Documento"
4. **Ver resultados**: Los nombres encontrados se mostrarán con su nivel de confianza y contexto

## 🔧 API Endpoints

### POST /upload
Sube y analiza un documento
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@documento.pdf"
```

### POST /analyze-text
Analiza texto directamente
```bash
curl -X POST "http://localhost:8000/analyze-text" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{"text": "Juan Pérez es el director del proyecto"}'
```

### GET /health
Verifica el estado de la API
```bash
curl "http://localhost:8000/health"
```

## 📊 Ejemplo de Respuesta

```json
{
  "success": true,
  "message": "Análisis completado. Se encontraron 3 persona(s)",
  "persons": [
    {
      "name": "Juan Pérez",
      "confidence": 0.85,
      "context": "Juan Pérez es el director del proyecto de desarrollo..."
    },
    {
      "name": "María García",
      "confidence": 0.92,
      "context": "La ingeniera María García lidera el equipo técnico..."
    }
  ],
  "total_persons": 3
}
```

## 🎯 Características del ML

### Métodos de Extracción
1. **spaCy**: Reconocimiento de entidades nombradas
2. **NLTK**: Análisis sintáctico y chunking
3. **Patrones Regex**: Detección de formatos de nombres

### Validación
- Filtrado de palabras comunes
- Verificación de formato (mayúsculas iniciales)
- Eliminación de duplicados
- Cálculo de confianza

### Contexto
- Extracción de texto alrededor del nombre
- Limpieza y formateo del contexto
- Límite de caracteres para legibilidad

## 🔍 Troubleshooting

### Frontend no se conecta al Backend
- Verifica que el backend esté ejecutándose en puerto 8000
- Revisa la consola del navegador para errores CORS
- Asegúrate de que ambos servicios estén activos

### Error al procesar archivos
- Verifica el formato del archivo (PDF, Word, Excel)
- El tamaño máximo es 10MB
- Revisa los logs del backend para más detalles

### Problemas con spaCy/NLTK
```bash
# Reinstalar spaCy
pip uninstall spacy
pip install spacy
python -m spacy download en_core_web_sm

# Descargar datos NLTK
python -c "import nltk; nltk.download('all')"
```

## 🧪 Testing

### Frontend
```bash
cd frontend
npm test
```

### Backend
```bash
cd backend
pytest
```

## 📈 Mejoras Futuras

- [ ] Soporte para más idiomas
- [ ] Extracción de emails y teléfonos
- [ ] Análisis de sentimientos
- [ ] Exportación de resultados
- [ ] Autenticación de usuarios
- [ ] Base de datos para historial
- [ ] API rate limiting
- [ ] Docker containers

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👥 Autores

- Desarrollado con ❤️ para análisis de documentos

---

**¡Disfruta analizando tus documentos! 📄✨** 