#!/bin/bash

# Script de inicio rápido para el Analizador de Documentos
# Ejecuta tanto el frontend como el backend

echo "🚀 Iniciando Analizador de Documentos..."
echo "========================================"

# Función para verificar si un puerto está en uso
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo "⚠️  Puerto $1 ya está en uso"
        return 1
    else
        return 0
    fi
}

# Función para matar procesos en un puerto
kill_port() {
    if lsof -ti:$1 > /dev/null 2>&1; then
        echo "🔄 Deteniendo proceso en puerto $1..."
        lsof -ti:$1 | xargs kill -9
        sleep 2
    fi
}

# Verificar y limpiar puertos si es necesario
echo "🔍 Verificando puertos..."
if ! check_port 3000; then
    read -p "¿Deseas detener el proceso en el puerto 3000? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        kill_port 3000
    else
        echo "❌ No se puede iniciar el frontend. Puerto 3000 ocupado."
        exit 1
    fi
fi

if ! check_port 8000; then
    read -p "¿Deseas detener el proceso en el puerto 8000? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        kill_port 8000
    else
        echo "❌ No se puede iniciar el backend. Puerto 8000 ocupado."
        exit 1
    fi
fi

# Función para manejar la salida del script
cleanup() {
    echo ""
    echo "🛑 Deteniendo servicios..."
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "✅ Frontend detenido"
    fi
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "✅ Backend detenido"
    fi
    exit 0
}

# Configurar trap para manejar Ctrl+C
trap cleanup SIGINT SIGTERM

# Verificar que los directorios existen
if [ ! -d "frontend" ]; then
    echo "❌ Directorio 'frontend' no encontrado"
    exit 1
fi

if [ ! -d "backend" ]; then
    echo "❌ Directorio 'backend' no encontrado"
    exit 1
fi

# Verificar que las dependencias están instaladas
echo "🔍 Verificando dependencias..."

# Verificar frontend
if [ ! -d "frontend/node_modules" ]; then
    echo "⚠️  Dependencias del frontend no instaladas"
    echo "🔄 Instalando dependencias del frontend..."
    cd frontend
    npm install
    if [ $? -ne 0 ]; then
        echo "❌ Error instalando dependencias del frontend"
        exit 1
    fi
    cd ..
fi

# Verificar backend
if [ ! -d "backend/venv" ]; then
    echo "⚠️  Entorno virtual del backend no encontrado"
    echo "🔄 Configurando backend..."
    cd backend
    python setup.py
    if [ $? -ne 0 ]; then
        echo "❌ Error configurando backend"
        exit 1
    fi
    cd ..
fi

echo "✅ Dependencias verificadas"

# Iniciar backend
echo "🔄 Iniciando backend..."
cd backend
source venv/bin/activate
python main.py &
BACKEND_PID=$!
cd ..

# Esperar un momento para que el backend se inicie
sleep 3

# Verificar que el backend está funcionando
if ! check_port 8000; then
    echo "❌ Error iniciando backend"
    cleanup
fi

echo "✅ Backend iniciado en http://localhost:8000"

# Iniciar frontend
echo "🔄 Iniciando frontend..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

# Esperar un momento para que el frontend se inicie
sleep 5

# Verificar que el frontend está funcionando
if ! check_port 3000; then
    echo "❌ Error iniciando frontend"
    cleanup
fi

echo "✅ Frontend iniciado en http://localhost:3000"

echo ""
echo "🎉 ¡Analizador de Documentos iniciado exitosamente!"
echo "=================================================="
echo "📱 Frontend: http://localhost:3000"
echo "🔧 Backend:  http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "💡 Presiona Ctrl+C para detener ambos servicios"
echo ""

# Mantener el script ejecutándose
wait 