#!/usr/bin/env python3
"""
Script de configuración para el backend del Analizador de Documentos
"""

import subprocess
import sys
import os
import platform

def run_command(command, description):
    """Ejecuta un comando y maneja errores"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completado")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error en {description}: {e}")
        print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Verifica la versión de Python"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Se requiere Python 3.8 o superior")
        print(f"Versión actual: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
    return True

def create_virtual_environment():
    """Crea el entorno virtual"""
    if os.path.exists("venv"):
        print("✅ Entorno virtual ya existe")
        return True
    
    return run_command("python -m venv venv", "Creando entorno virtual")

def install_dependencies():
    """Instala las dependencias"""
    # Determinar el comando de activación según el sistema operativo
    if platform.system() == "Windows":
        activate_cmd = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:
        activate_cmd = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    # Instalar dependencias
    return run_command(f"{pip_cmd} install -r requirements.txt", "Instalando dependencias")

def download_spacy_models():
    """Descarga modelos de spaCy"""
    if platform.system() == "Windows":
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    # Intentar descargar modelo en español
    print("🔄 Descargando modelos de spaCy...")
    
    # Modelo en español
    if run_command(f"{python_cmd} -m spacy download es_core_news_sm", "Descargando modelo spaCy en español"):
        print("✅ Modelo en español descargado")
    else:
        # Fallback al modelo en inglés
        if run_command(f"{python_cmd} -m spacy download en_core_web_sm", "Descargando modelo spaCy en inglés"):
            print("✅ Modelo en inglés descargado (fallback)")
        else:
            print("⚠️ No se pudieron descargar modelos de spaCy")
            print("   La aplicación funcionará con capacidades limitadas")

def download_nltk_data():
    """Descarga datos de NLTK"""
    if platform.system() == "Windows":
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    nltk_script = """
import nltk
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')
try:
    nltk.data.find('chunkers/maxent_ne_chunker')
except LookupError:
    nltk.download('maxent_ne_chunker')
try:
    nltk.data.find('corpora/words')
except LookupError:
    nltk.download('words')
print("NLTK data downloaded successfully")
"""
    
    # Guardar script temporal
    with open("temp_nltk_setup.py", "w") as f:
        f.write(nltk_script)
    
    success = run_command(f"{python_cmd} temp_nltk_setup.py", "Descargando datos de NLTK")
    
    # Limpiar archivo temporal
    if os.path.exists("temp_nltk_setup.py"):
        os.remove("temp_nltk_setup.py")
    
    return success

def create_env_file():
    """Crea archivo .env con configuración básica"""
    env_content = """# Configuración del servidor
HOST=0.0.0.0
PORT=8000

# Configuración de CORS
ALLOWED_ORIGINS=http://localhost:3000

# Configuración de logging
LOG_LEVEL=INFO
"""
    
    if not os.path.exists(".env"):
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ Archivo .env creado")
    else:
        print("✅ Archivo .env ya existe")

def main():
    """Función principal de configuración"""
    print("🚀 Configurando Backend del Analizador de Documentos")
    print("=" * 50)
    
    # Verificar Python
    if not check_python_version():
        sys.exit(1)
    
    # Crear entorno virtual
    if not create_virtual_environment():
        print("❌ No se pudo crear el entorno virtual")
        sys.exit(1)
    
    # Instalar dependencias
    if not install_dependencies():
        print("❌ No se pudieron instalar las dependencias")
        sys.exit(1)
    
    # Descargar modelos de spaCy
    download_spacy_models()
    
    # Descargar datos de NLTK
    if not download_nltk_data():
        print("⚠️ No se pudieron descargar todos los datos de NLTK")
    
    # Crear archivo .env
    create_env_file()
    
    print("\n" + "=" * 50)
    print("✅ Configuración completada exitosamente!")
    print("\n📋 Para ejecutar el backend:")
    
    if platform.system() == "Windows":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    
    print("   python main.py")
    print("\n🌐 El backend estará disponible en: http://localhost:8000")
    print("📚 Documentación: http://localhost:8000/docs")

if __name__ == "__main__":
    main() 