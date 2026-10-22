
# Email Threat Analyzer

Sistema inteligente de análisis y clasificación de correos electrónicos mediante inteligencia artificial para la detección de amenazas cibernéticas.

## Descripción

Proyecto académico que consiste en desarrollar una extensión de Google Chrome para analizar correos electrónicos y clasificarlos en:

- Seguro
- Spam
- Posible amenaza

El análisis se iniciará manualmente desde la extensión.

## Arquitectura

- Frontend: extensión de Chrome (Manifest V3, HTML, CSS y JavaScript).
- Backend: Python y FastAPI local.
- Inteligencia artificial: modelo de clasificación por definir y evaluar.
- Base de datos: SQLite (propuesta para una etapa posterior).
- Integración inicial: lectura autorizada del correo abierto en Gmail mediante DOM.

## Estructura del proyecto

- `extension/`: interfaz y componentes de Chrome.
- `backend/`: API y procesamiento de solicitudes.
- `ml/`: entrenamiento y evaluación del modelo.
- `docs/`: documentación técnica y evidencias.

## Estado actual

Proyecto en desarrollo. La arquitectura inicial está aprobada y el entorno de programación se está preparando.

Las funcionalidades de análisis todavía no están implementadas.

## Seguridad

El análisis requerirá una acción explícita del usuario. No se abrirán enlaces sospechosos ni se ejecutarán archivos adjuntos automáticamente.
