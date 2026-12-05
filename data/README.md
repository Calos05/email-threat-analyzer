# Datos del Email Threat Analyzer

Esta estructura contiene plantillas CSV para reconstruir los conjuntos de datos.

IMPORTANTE:
- Los CSV incluidos contienen únicamente encabezados; no incluyen correos reales.
- No entrenes los modelos con estos archivos vacíos.
- Coloca los datasets originales en `raw` y adapta los scripts de preparación para generar los archivos de `processed`.
- No inventes etiquetas ni copies registros entre entrenamiento, validación y prueba.

## Esquemas esperados

### MEAJOR / phishing
Columnas: `subject,body,label,source,language`
- `label`: 0 = legítimo, 1 = phishing.
- `source`: procedencia del registro.
- `language`: idioma del correo.

### HAM/SPAM
Columnas: `text,label`
- `label`: 0 = HAM (deseado/legítimo), 1 = SPAM.

Los nombres de archivos son los que esperan los scripts de entrenamiento compartidos.
