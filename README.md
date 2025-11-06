# FacturaTeam Analyzer

Aplicación web para análisis y distribución equitativa de pagos en consumos grupales, con soporte para invitados especiales (cumpleañeros) que no pagan.

## Descripción

FacturaTeam Analyzer es una herramienta desarrollada en Python que permite analizar facturas de consumos grupales y calcular automáticamente cuánto debe pagar cada persona, considerando:

- Consumo individual de cada persona
- Redistribución del consumo de la persona cumpleañera entre los demás
- Distribución equitativa de propina entre quienes pagan
- Visualizaciones interactivas y modernas

## Características

- **Carga de archivos Excel** con estructura definida
- **Identificación automática** de la persona cumpleañera
- **Cálculo preciso** de distribución de pagos
- **Visualizaciones interactivas** con Plotly
- **Dashboard moderno y sobrio** diseñado para uso profesional
- **Desglose detallado** por persona, categoría e items

## Tecnologías utilizadas

- **Python 3.11+**
- **Streamlit** - Framework para aplicaciones web
- **Pandas** - Procesamiento y análisis de datos
- **Plotly** - Visualizaciones interactivas
- **OpenPyXL** - Lectura de archivos Excel

## Estructura del proyecto

```
factura-team-analyzer/
│
├── Factura.xlsx          # Archivo de datos
├── app.py                # Aplicación principal
├── requirements.txt      # Dependencias
├── README.md             # Documentación
└── .gitignore            # Archivos a ignorar en Git
```

## Instalación y ejecución local

### Prerrequisitos

- Python 3.11 o superior
- pip (gestor de paquetes de Python)

### Pasos

1. Clonar el repositorio:
```bash
git clone https://github.com/tu-usuario/factura-team-analyzer.git
cd factura-team-analyzer
```

2. Crear un entorno virtual (recomendado):
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Ejecutar la aplicación:
```bash
streamlit run app.py
```

5. Abrir el navegador en `http://localhost:8501`

## Estructura del archivo Excel

El archivo debe contener las siguientes columnas:

| Persona | Item | Categoria | Valor | Es_Cumpleañera |
|---------|------|-----------|-------|----------------|
| Juan | Pizza | Comida | 30000 | No |
| María | Ensalada | Comida | 20000 | No |
| Ana | Hamburguesa | Comida | 25000 | Sí |
| VALORES_GLOBAL | Propina | Propina | 18000 | - |

### Columnas

- **Persona**: Nombre de la persona que consumió
- **Item**: Descripción del producto/servicio
- **Categoria**: Clasificación (Comida, Bebida, etc.)
- **Valor**: Monto en pesos colombianos
- **Es_Cumpleañera**: "Sí" para la cumpleañera, "No" para el resto

### Valores globales

Los valores que se distribuyen equitativamente (como propina) deben tener:
- `Persona = "VALORES_GLOBAL"`
- `Categoria = "Propina"`

## Lógica de distribución

### Para la persona cumpleañera:
- **Pago total = $0**

### Para las demás personas:
```
Pago = Consumo_Propio + (Consumo_Cumpleañera / N_Personas_Que_Pagan) + (Propina / N_Personas_Que_Pagan)
```

Donde:
- `N_Personas_Que_Pagan` = Total de personas - 1 (excluye a la cumpleañera)

## Deployment en AWS EC2

### 1. Lanzar instancia EC2

1. Acceder a la consola de AWS EC2
2. Lanzar nueva instancia:
   - **AMI**: Ubuntu Server 22.04 LTS
   - **Tipo**: t2.micro (Free Tier eligible)
   - **Security Group**: Crear o seleccionar uno existente
     - Agregar regla: Custom TCP, Puerto 8501, Origen: 0.0.0.0/0
   - **Key Pair**: Crear o usar existente para SSH

### 2. Conectarse a la instancia

```bash
ssh -i "tu-clave.pem" ubuntu@tu-ip-publica
```

### 3. Configurar el servidor

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python y pip
sudo apt install python3-pip python3-venv git -y

# Clonar repositorio
git clone https://github.com/tu-usuario/factura-team-analyzer.git
cd factura-team-analyzer

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 4. Ejecutar Streamlit en segundo plano

Opción A - Usando screen:
```bash
screen -S streamlit
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
# Presionar Ctrl+A, luego D para salir del screen
```

Opción B - Usando systemd (recomendado para producción):

Crear archivo `/etc/systemd/system/streamlit.service`:
```ini
[Unit]
Description=Streamlit App
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/factura-team-analyzer
Environment="PATH=/home/ubuntu/factura-team-analyzer/venv/bin"
ExecStart=/home/ubuntu/factura-team-analyzer/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0

[Install]
WantedBy=multi-user.target
```

Activar servicio:
```bash
sudo systemctl daemon-reload
sudo systemctl enable streamlit
sudo systemctl start streamlit
sudo systemctl status streamlit
```

### 5. Acceder a la aplicación

Abrir navegador en: `http://TU_IP_PUBLICA:8501`

### Opcional: Configurar dominio y HTTPS

Para configurar un dominio personalizado con HTTPS, se recomienda usar nginx como reverse proxy y Let's Encrypt para certificados SSL.

## Capturas de pantalla

_Proximamente: Screenshots del dashboard en funcionamiento_

## Mejoras futuras

- Subir múltiples archivos Excel
- Selector dinámico de cumpleañera en la interfaz
- Exportar resultados a PDF/Excel
- Configuración de dominio personalizado con HTTPS
- Agregar autenticación de usuarios

## Contribuciones

Este es un proyecto personal de práctica. Si deseas sugerir mejoras, abre un issue o pull request.

## Licencia

MIT License - Libre para uso personal y educativo

## Autor

Desarrollado como proyecto de práctica para demostrar habilidades en:
- Análisis de datos con Python
- Desarrollo de aplicaciones web con Streamlit
- Visualización de datos con Plotly
- Deployment en AWS EC2
- DevOps básico

---

**Nota**: Este proyecto es para uso educativo y personal. Los cálculos son aproximados y no constituyen asesoría financiera.
