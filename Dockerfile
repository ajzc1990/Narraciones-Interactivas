# 1. Usamos la imagen oficial de Python 3.12 (versión ligera)
FROM python:3.12-slim

# 2. Variables de entorno para optimizar Python en Docker
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Instalamos dependencias del sistema necesarias para PyAudio y pyodbc
# Nota: Agregué dependencias para SQL Server (pyodbc) por si las necesitas, 
# ya que vi 'mssql-django' en tu log de errores.
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    libportaudio2 \
    portaudio19-dev \
    libasound2-dev \
    # Dependencias para SQL Server (opcional pero recomendado si usas mssql)
    curl \
    gnupg \
    unixodbc-dev \
    && rm -rf /var/lib/apt/lists/*

# 4. Establecemos el directorio de trabajo
WORKDIR /app

# 5. Copiamos e instalamos los requerimientos de Python
# Usamos --no-cache-dir para que la imagen sea más ligera
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 6. Copiamos el resto del código del proyecto
COPY . .

# 7. Exponemos el puerto (por defecto para Django es 8000)
EXPOSE 8000

# 8. Comando para arrancar la aplicación
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]