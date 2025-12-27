# F1 Race Winner Predictor

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.15-orange.svg)](https://www.tensorflow.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Sistema de predicción de ganadores de carreras de Fórmula 1 usando Deep Learning. Predice probabilidades de victoria basándose en datos históricos, rendimiento del piloto, equipo y circuito.

## Descripción del Proyecto

Aplicación web que combina análisis de datos históricos de F1 con modelos de Deep Learning para predecir el ganador de la próxima carrera. Utiliza datos en tiempo real de la API de Ergast F1 y modelos entrenados con redes neuronales profundas.

### Características Principales

**Predicción en Tiempo Real**
- Predicciones para la próxima carrera del calendario F1
- Probabilidades de victoria para cada piloto (Top 10)
- Actualización automática con calendario oficial
- Score de compatibilidad basado en múltiples factores

**Modelos de Machine Learning**
- Red neuronal profunda (Deep Learning) con TensorFlow
- Preprocessamiento con StandardScaler y SimpleImputer
- Calibración de temperatura para probabilidades precisas
- 11 features predictoras optimizadas

**Interfaz Profesional**
- Diseño inspirado en F1 oficial
- Visualización de circuitos con mapas SVG
- Información detallada de cada carrera
- Animaciones y efectos visuales F1

**Integración de Datos**
- API Ergast F1 para calendario y resultados
- Datos históricos de rendimiento de pilotos
- Información de equipos y circuitos 2025
- Mapas de circuitos de Wikimedia Commons

## Stack Tecnológico

### Backend

```
Python 3.11
├── Flask 3.0.2 (Framework web)
├── TensorFlow 2.15 (Deep Learning)
├── scikit-learn 1.6.1 (Preprocessing)
├── pandas 2.1.3 (Análisis de datos)
├── NumPy 1.26.4 (Operaciones numéricas)
└── gunicorn 21.2.0 (WSGI server)
```

### Frontend

```
JavaScript ES6+
├── Fetch API (Peticiones HTTP)
├── CSS3 (Estilos F1 oficial)
└── SVG (Mapas de circuitos)
```

### APIs Externas

- **Ergast F1 API**: Datos históricos y calendario
- **Wikimedia Commons**: Mapas SVG de circuitos
- **OpenStreetMap**: Mapas estáticos de respaldo
- **Flagcdn**: Banderas de países

## Arquitectura del Sistema

### Flujo de Datos

```
┌─────────────────┐
│   Usuario Web   │
└────────┬────────┘
         │ HTTP Request
         ▼
┌─────────────────┐
│   Flask App     │
│  (app.py)       │
└────────┬────────┘
         │
         ├─────► DataLoader ──────► Ergast API
         │        (datos en vivo)
         │
         ├─────► F1Predictor ─────► Modelos ML
         │        (predicción)      (.h5, .joblib)
         │
         └─────► Track Maps ──────► Wikimedia
                  (visualización)
```

### Componentes Principales

**1. DataLoader** (`src/data_loader.py`)
- Obtiene calendario de carreras actual
- Construye features para predicción
- Calcula estadísticas históricas de pilotos y equipos
- Maneja datos de qualifying y resultados

**2. F1Predictor** (`src/predictor.py`)
- Carga modelos entrenados (H5, Joblib)
- Preprocessa datos de entrada
- Genera predicciones con probabilidades calibradas
- Aplica softmax con temperatura

**3. Flask API** (`app.py`)
- Endpoint `/` - Página principal con info de carrera
- Endpoint `/api/predict` - Predicción en JSON
- Endpoint `/track-map` - Mapas de circuitos dinámicos

## Instalación y Configuración

### Requisitos Previos

- Python 3.11+
- pip (gestor de paquetes)
- 4GB RAM mínimo
- Conexión a internet

### Instalación Local

```bash
# 1. Clonar repositorio
git clone https://github.com/Daniromero1410/f1-race-predictor.git
cd f1-race-predictor

# 2. Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# o
.venv\Scripts\activate  # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar aplicación
python app.py
```

La aplicación estará disponible en `http://localhost:8080`

### Variables de Entorno

```bash
# .env (opcional)
SECRET_KEY=tu-clave-secreta-aqui
PORT=8080
TF_CPP_MIN_LOG_LEVEL=2  # Reduce logs de TensorFlow
```

## Uso

### Interfaz Web

1. Acceder a `http://localhost:8080`
2. Ver información de la próxima carrera
3. Visualizar mapa del circuito
4. Click en "PREDECIR GANADOR"
5. Ver probabilidades de victoria de cada piloto

### API REST

#### GET `/api/predict`

Obtiene predicción para la próxima carrera.

**Response:**
```json
{
  "success": true,
  "race": {
    "year": 2025,
    "round": 1,
    "name": "Australian Grand Prix",
    "date": "2025-03-16",
    "circuit": "Albert Park Circuit",
    "location": "Melbourne",
    "country": "Australia",
    "lat": -37.8497,
    "lng": 144.968,
    "laps": 58
  },
  "predictions": [
    {
      "position": 1,
      "code": "VER",
      "name": "Max Verstappen",
      "team": "Red Bull Racing",
      "probability": 45.2,
      "color": "#3671C6",
      "number": "1",
      "country": "NED",
      "image": "https://..."
    }
    // ... más pilotos
  ]
}
```

#### GET `/track-map`

Obtiene imagen del circuito.

**Query Parameters:**
- `c` / `circuit`: Nombre del circuito (requerido)
- `name`: Nombre de la carrera (opcional)
- `lat`, `lng`: Coordenadas (opcional, para fallback OSM)
- `w`: Ancho de imagen (default: 1400)

**Response:** Imagen (SVG o PNG)

## Features del Modelo

### Variables Predictoras (11 features)

El modelo utiliza las siguientes features:

**Rendimiento del Piloto:**
- `drv_pts_prev`: Puntos en carrera anterior
- `drv_last3`: Promedio últimas 3 carreras
- `drv_last5`: Promedio últimas 5 carreras
- `season_pts_sofar`: Puntos acumulados en temporada

**Rendimiento del Equipo:**
- `team_last3`: Promedio equipo últimas 3 carreras
- `team_last5`: Promedio equipo últimas 5 carreras

**Histórico del Circuito:**
- `pos_hist_avg`: Posición promedio en este circuito
- `grid_hist_avg`: Grid promedio en este circuito

**Qualifying:**
- `qualy_last3`: Posición qualifying últimas 3 carreras
- `qualy_last5`: Posición qualifying últimas 5 carreras

### Pipeline de Procesamiento

```
Input Data (11 features)
    ↓
SimpleImputer (estrategia: media)
    ↓
StandardScaler (normalización)
    ↓
Red Neuronal TensorFlow
    ↓
Softmax con temperatura
    ↓
Probabilidades de victoria (%)
```

## Estructura del Proyecto

```
f1-race-predictor/
├── app.py                      # Aplicación Flask principal
├── config.py                   # Configuración (pilotos 2025, features)
├── requirements.txt            # Dependencias Python
├── runtime.txt                 # Versión de Python
├── dockerfile                  # Configuración Docker
├── procfile                    # Configuración Heroku/Render
├── .gitignore                  # Exclusiones de Git
│
├── src/
│   ├── __init__.py
│   ├── predictor.py           # Clase F1Predictor
│   ├── data_loader.py         # Clase DataLoader
│   └── utils.py               # Utilidades
│
├── models/
│   ├── best_dl_model.h5       # Red neuronal entrenada
│   ├── best_dl_imputer.joblib # Imputador de valores
│   ├── best_dl_scaler.joblib  # Escalador de features
│   └── best_dl_temperature.json # Parámetro de calibración
│
├── static/
│   ├── css/
│   │   └── style.css          # Estilos F1 oficial
│   ├── js/
│   │   └── main.js            # Lógica del frontend
│   └── images/
│       └── tracks/
│           └── cota.png       # Circuit of the Americas
│
└── templates/
    └── index.html             # Página principal
```

## Pilotos y Equipos 2025

El sistema incluye la parrilla completa de F1 2025:

| Equipo | Piloto 1 | Piloto 2 |
|--------|----------|----------|
| Red Bull Racing | Max Verstappen (VER) | Liam Lawson (LAW) |
| Ferrari | Lewis Hamilton (HAM) | Charles Leclerc (LEC) |
| McLaren | Lando Norris (NOR) | Oscar Piastri (PIA) |
| Mercedes | George Russell (RUS) | Andrea Kimi Antonelli (ANT) |
| Aston Martin | Fernando Alonso (ALO) | Lance Stroll (STR) |
| Alpine | Pierre Gasly (GAS) | Jack Doohan (DOO) |
| Sauber | Nico Hulkenberg (HUL) | Gabriel Bortoleto (BOR) |
| RB | Yuki Tsunoda (TSU) | Isack Hadjar (HAD) |
| Williams | Alexander Albon (ALB) | Carlos Sainz (SAI) |
| Haas | Oliver Bearman (BEA) | Esteban Ocon (OCO) |

## Despliegue

### Docker

```bash
# Construir imagen
docker build -t f1-predictor .

# Ejecutar contenedor
docker run -p 8080:8080 f1-predictor
```

**Dockerfile incluido con:**
- Python 3.11-slim
- Optimizaciones para TensorFlow
- Gunicorn con workers configurados

### Render

1. Conectar repositorio de GitHub
2. Configurar:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Environment**: Python 3.11

### Heroku

```bash
# Login
heroku login

# Crear app
heroku create f1-predictor-app

# Deploy
git push heroku main

# Abrir
heroku open
```

## Desarrollo

### Agregar Nuevos Pilotos

Editar `config.py`:

```python
DRIVERS_2025 = {
    "NEW": {
        "name": "Nuevo Piloto",
        "team": "Nombre del Equipo",
        "color": "#HEXCOLOR",
        "number": "99",
        "country": "ISO3",  # Ej: "ESP", "GBR", "NED"
        "image": "URL_IMAGEN"
    }
}
```

### Actualizar Modelos

Para reentrenar el modelo:

1. Preparar datos con las mismas 11 features
2. Entrenar red neuronal
3. Guardar artifacts:
   ```python
   model.save("models/best_dl_model.h5")
   joblib.dump(imputer, "models/best_dl_imputer.joblib")
   joblib.dump(scaler, "models/best_dl_scaler.joblib")
   ```
4. Guardar temperatura (opcional):
   ```python
   import json
   with open("models/best_dl_temperature.json", "w") as f:
       json.dump({"temperature": 1.0}, f)
   ```
5. Reiniciar aplicación

### Agregar Mapas de Circuitos

Para agregar un mapa local:

1. Obtener imagen SVG o PNG del circuito
2. Guardar en `static/images/tracks/`
3. Actualizar `TRACK_FILE_MAP` en `app.py`:
   ```python
   TRACK_FILE_MAP = {
       "nombredelcircuito": "nombre_archivo.svg"
   }
   ```

## Troubleshooting

### Error: Modelos no cargan

```python
# Verificar que existen los archivos
ls -lh models/
# Deben existir: best_dl_model.h5, best_dl_imputer.joblib, best_dl_scaler.joblib
```

**Solución:** Asegurarse que los modelos estén en la carpeta correcta y no estén corruptos.

### Error: No encuentra próxima carrera

```bash
# Verificar conexión a Ergast API
curl https://api.jolpi.ca/ergast/f1/current.json
```

**Solución:** Si la API está caída, el sistema intentará usar temporada anterior.

### Error: Mapa de circuito no carga

**Posibles causas:**
1. Circuito no está en `TRACK_FILE_MAP`
2. Wikimedia Commons no responde
3. No hay coordenadas lat/lng

**Soluciones:**
- Agregar archivo local en `static/images/tracks/`
- Sistema usa fallback automático a OpenStreetMap
- Última opción: placeholder genérico

### Error: Dependencias de TensorFlow

```bash
# Si hay problemas con TensorFlow
pip uninstall tensorflow tensorflow-cpu
pip install tensorflow-cpu==2.15.0
```

## Roadmap

### Versión 1.1
- [ ] Predicción de podio (Top 3)
- [ ] Histórico de predicciones
- [ ] Comparación con resultados reales
- [ ] Accuracy del modelo por circuito

### Versión 1.2
- [ ] Predicción de qualifying
- [ ] Predicción de vuelta rápida
- [ ] Análisis de weather impact
- [ ] Predicción de estrategia de neumáticos

### Versión 2.0
- [ ] Dashboard de análisis
- [ ] Modelo ensemble (RF + XGBoost + DL)
- [ ] API pública con rate limiting
- [ ] Tests automatizados
- [ ] Aplicación móvil

## Contribuciones

Este proyecto está abierto a contribuciones:

**Áreas de interés:**
- Mejora de modelos ML
- Nuevas features predictoras
- Optimización de rendimiento
- Tests automatizados
- Documentación

**Proceso:**
1. Fork del repositorio
2. Crear branch: `git checkout -b feature/nueva-funcionalidad`
3. Commit: `git commit -m "feat: descripción"`
4. Push: `git push origin feature/nueva-funcionalidad`
5. Abrir Pull Request

## Limitaciones

### Técnicas

- **Datos históricos**: Limitado a datos disponibles en Ergast API
- **Qualifying**: Puede no estar disponible para carrera actual
- **Weather**: No incluye predicción meteorológica
- **Incidentes**: No predice DNF o Safety Cars
- **Estrategia**: No considera estrategia de neumáticos

### Rendimiento

- **Carga de modelo**: ~2-3 segundos en primer request (lazy loading)
- **Predicción**: ~500ms por carrera
- **API externa**: Dependiente de disponibilidad de Ergast
- **Memoria**: ~500MB RAM con modelo cargado

## Créditos

### Datos

- **Ergast F1 API**: Datos históricos de F1
- **Wikimedia Commons**: Mapas de circuitos SVG
- **Formula1.com**: Imágenes oficiales de pilotos
- **Flagcdn**: Banderas de países

### Tecnologías

- Flask (Pallets Projects)
- TensorFlow (Google)
- scikit-learn (Community)
- Gunicorn (WSGI Server)

## Autor

**Daniel Romero**  
Ingeniero de Software

**Afiliación:**  
Universidad de Santander (UDES)  
Bucaramanga, Santander, Colombia

**Contacto:**  
- Email: danielromero.software@gmail.com
- LinkedIn: [daniromerosoftware](https://www.linkedin.com/in/daniromerosoftware)
- GitHub: [Daniromero1410](https://github.com/Daniromero1410)

## Licencia

MIT License - Ver archivo LICENSE para detalles

## Disclaimer

Este proyecto es con fines educativos y de entretenimiento. Las predicciones son estimaciones basadas en datos históricos y no garantizan resultados reales. **NO usar para apuestas deportivas.**

## Agradecimientos

- Comunidad de F1 por el apoyo
- Ergast Developer API por los datos
- Equipos y pilotos de F1 2025
- Comunidad open-source de Python/ML

---

**Versión:** 1.0  
**Última actualización:** Diciembre 2024  
**Estado:** Producción  
**Tipo:** Aplicación Web con Machine Learning
