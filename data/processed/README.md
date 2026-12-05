# Datos procesados

Los siguientes archivos son salidas esperadas de los scripts de preparación y división. Por ahora son plantillas vacías con encabezados, no contienen ejemplos ni datos entrenables.

- `meajor_clean.csv`: subject, body, label, source, language
- `meajor_ready.csv`: subject, body, label, source, language
- `phishing_train.csv`, `phishing_validation.csv`, `phishing_test.csv`: subject, body, label, source
- `train.csv`, `validation.csv`, `test.csv`: text, label

Genera estos archivos desde los datasets originales después de limpiar, deduplicar y dividir los registros.
