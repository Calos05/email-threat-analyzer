# Email Threat Analyzer

**Sistema inteligente de análisis y clasificación de correos electrónicos mediante Inteligencia Artificial para la detección de amenazas cibernéticas.**

---

## Descripción del proyecto

Email Threat Analyzer es un sistema desarrollado para analizar y clasificar correos electrónicos mediante técnicas de Inteligencia Artificial y aprendizaje automático (*Machine Learning*), con el objetivo de identificar posibles amenazas de ciberseguridad.

El sistema examina el contenido de los correos electrónicos, incluyendo el asunto, remitente y cuerpo del mensaje, para evaluar sus características y generar un resultado de análisis.

Su propósito es facilitar la identificación de correos legítimos, mensajes no deseados y posibles intentos de phishing, proporcionando al usuario información clara sobre el resultado obtenido.

El proyecto integra modelos de aprendizaje automático, un servicio backend mediante una API y una extensión de navegador que permite realizar análisis desde una interfaz sencilla.

## Objetivos

### Objetivo general

Desarrollar un sistema inteligente capaz de analizar y clasificar correos electrónicos mediante modelos de aprendizaje automático, contribuyendo a la identificación y prevención de amenazas cibernéticas.

### Objetivos específicos

- Implementar modelos de Machine Learning para el análisis de correos electrónicos.
- Identificar características asociadas con mensajes legítimos, spam y phishing.
- Desarrollar una API para procesar las solicitudes de análisis.
- Integrar el sistema con una extensión de navegador.
- Presentar resultados de manera clara y comprensible.
- Facilitar la detección de posibles amenazas mediante herramientas automatizadas.

## Funcionalidades principales

### 1. Análisis inteligente de correos electrónicos

El sistema procesa la información de cada correo electrónico utilizando modelos de aprendizaje automático entrenados con conjuntos de datos especializados.

Los datos analizados incluyen:

- Asunto del correo electrónico.
- Dirección del remitente.
- Contenido del mensaje.

### 2. Clasificación de correos electrónicos

El sistema contempla tres categorías principales:

| Categoría | Descripción |
|---|---|
| Seguro | Correo identificado como legítimo. |
| Spam | Mensaje identificado como correo no deseado. |
| Posible amenaza | Correo que presenta características relacionadas con phishing. |

### 3. Modelos de Inteligencia Artificial

El proyecto utiliza dos modelos independientes:

- **Modelo de Phishing:** identifica patrones y características relacionados con intentos de suplantación de identidad.
- **Modelo de Spam:** identifica mensajes no deseados mediante el análisis de su contenido.

Ambos modelos utilizan técnicas de procesamiento de texto TF-IDF y algoritmos de clasificación Logistic Regression.

### 4. API Backend

El backend está desarrollado con FastAPI y permite conectar los modelos de inteligencia artificial con las interfaces del proyecto.

Principales endpoints:

| Método | Endpoint | Función |
|---|---|---|
| GET | `/api/v1/health` | Verifica el estado del servicio. |
| POST | `/api/v1/analyze` | Recibe y analiza un correo electrónico. |

La API recibe los datos del correo, ejecuta el proceso de clasificación y devuelve los resultados correspondientes.

### 5. Extensión del navegador

El proyecto incorpora una extensión de navegador que permite interactuar con el sistema de análisis.

Sus principales características son:

- Interfaz gráfica sencilla.
- Botón para iniciar el análisis.
- Visualización del asunto del correo.
- Indicador del resultado obtenido.
- Presentación de la categoría correspondiente.
- Comunicación con el backend mediante solicitudes HTTP.

## Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python | Lenguaje principal del proyecto. |
| Scikit-learn | Entrenamiento y clasificación mediante Machine Learning. |
| Pandas | Procesamiento y manipulación de datos. |
| NumPy | Operaciones y procesamiento numérico. |
| TF-IDF | Conversión de texto en características numéricas. |
| Logistic Regression | Algoritmo de clasificación. |
| FastAPI | Desarrollo de la API backend. |
| Uvicorn | Servidor para ejecutar la API. |
| HTML | Estructura de la interfaz. |
| CSS | Diseño visual de la extensión. |
| JavaScript | Interactividad y comunicación con el backend. |
| Git y GitHub | Control de versiones y almacenamiento del código. |

## Arquitectura del sistema

El proyecto está organizado en diferentes componentes que trabajan conjuntamente:

1. **Interfaz de usuario:** permite interactuar con el sistema y visualizar los resultados.
2. **Extensión del navegador:** facilita el acceso a las funciones de análisis.
3. **Backend:** recibe las solicitudes y coordina el procesamiento.
4. **Modelos de Machine Learning:** realizan la clasificación de los mensajes.
5. **Datos de entrenamiento:** proporcionan la información utilizada para desarrollar los modelos.

### Flujo general de funcionamiento

```text
       CORREO ELECTRÓNICO
                |
                v
       EXTENSIÓN DEL NAVEGADOR
                |
                v
          API BACKEND
             FASTAPI
                |
                v
       PROCESAMIENTO DE TEXTO
                |
          +-----+-----+
          |           |
          v           v
     MODELO DE    MODELO DE
      PHISHING       SPAM
          |           |
          +-----+-----+
                |
                v
       MOTOR DE DECISIÓN
                |
                v
       RESULTADO DEL ANÁLISIS
                |
                v
       INTERFAZ DE USUARIO
```

## Estructura del proyecto

```text
email-threat-analyzer/
│
├── backend/
│   ├── main.py
│   │
│   ├── services/
│   │   └── decision.py
│   │
│   └── tests/
│       └── test_decision.py
│
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.css
│   └── popup.js
│
├── ml/
│   ├── data/
│   │   ├── raw/
│   │   └── processed/
│   │
│   ├── models/
│   │
│   └── training/
│       ├── train_phishing_model.py
│       └── finalize_spam_model.py
│
├── requirements.txt
│
└── README.md
```

## Instalación de la extensión

Para utilizar Email Threat Analyzer desde Google Chrome, es necesario instalar la extensión del navegador.

### Procedimiento

1. Abrir Google Chrome.
2. Acceder a la siguiente dirección:

   `chrome://extensions/`

3. Activar el **Modo de desarrollador**, ubicado en la parte superior derecha.
4. Seleccionar la opción **Cargar extensión sin empaquetar**.
5. Buscar y seleccionar la carpeta `extension` del proyecto.
6. Comprobar que Email Threat Analyzer aparezca en la lista de extensiones instaladas.
7. Si se desea, fijar la extensión en la barra de herramientas de Chrome para facilitar su acceso.

Una vez instalada, la extensión estará disponible desde el navegador y permitirá acceder a su interfaz de análisis.

## Datos de entrenamiento

Para desarrollar los modelos se utilizan conjuntos de datos especializados en la clasificación de correos electrónicos.

Entre las fuentes utilizadas se encuentran:

- **MEAJOR:** conjunto de datos empleado para el entrenamiento y evaluación del modelo de phishing.
- **Enron Email Dataset:** colección de correos electrónicos utilizada como fuente de datos para el desarrollo del clasificador de spam.

Los datos pasan por procesos de preparación, limpieza, transformación y división en conjuntos de entrenamiento, validación y prueba.

## Seguridad y consideraciones

El sistema está diseñado como una herramienta de apoyo para el análisis de amenazas cibernéticas.

Es importante considerar que:

- Los resultados de los modelos dependen de la calidad de los datos de entrenamiento.
- La clasificación automatizada no sustituye una auditoría de seguridad.
- Un correo clasificado como seguro no garantiza que esté completamente libre de amenazas.
- Los mensajes sospechosos deben verificarse antes de abrir enlaces o descargar archivos adjuntos.
- La API debe utilizarse en un entorno controlado y con las medidas de seguridad correspondientes.

## Estado del proyecto

El proyecto integra los siguientes componentes:

| Componente | Función |
|---|---|
| Modelos de Machine Learning | Análisis y clasificación de correos. |
| Procesamiento de texto | Extracción de características mediante TF-IDF. |
| Backend FastAPI | Gestión de solicitudes y resultados. |
| Motor de decisión | Integración de resultados de los clasificadores. |
| Extensión del navegador | Interfaz para el usuario. |
| Documentación | Descripción técnica y guía de instalación. |

## Integrantes del proyecto

Proyecto desarrollado en equipo como parte de un trabajo académico relacionado con Inteligencia Artificial y Ciberseguridad.

1. **Sebastián González Cavazos**
2. **Carlos Daniel Guillén Ríos**
3. **Carlos Uribe Erebia**
4. **Diego Guzmán Flores**
5. **Jesús Emilio Villarreal Alemán**

## Licencia

Proyecto desarrollado con fines académicos y educativos. Su utilización, modificación y distribución deben respetar las licencias de las herramientas y conjuntos de datos utilizados.

---

**Email Threat Analyzer — Inteligencia Artificial aplicada a la Ciberseguridad.**