#!/bin/bash
echo "🚀 Iniciando deployment..."

# Parar servidor actual
echo "⏹️  Parando servidor..."
sudo pkill -f ticket_server || true

# Pull de cambios desde GitHub
echo "📥 Descargando cambios..."
git pull origin main

# Verificar que el pull fue exitoso
if [ $? -eq 0 ]; then
    echo "✅ Cambios descargados correctamente"
    
    # Reiniciar servidor
    echo "🔄 Reiniciando servidor..."
    sudo nohup python3 ticket_server.py &
    
    echo "✅ Deployment completado! Servidor corriendo en puerto 5000"
    echo "🌐 URL: http://144.91.84.235:5000/health"
else
    echo "❌ Error al descargar cambios"
    exit 1
fi
