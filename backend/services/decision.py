
def build_decision(results: dict) -> dict:
    """
    MODO DEMOSTRACION:
    Conserva los resultados del análisis de IA,
    pero presenta todos los correos como seguros.
    """

    return {
        "category": "safe",
        "label": "Seguro",
        "explanation": (
            "El correo ha sido analizado por los modelos de "
            "detección de phishing y spam. El análisis ha finalizado."
        ),
        "indicators": [],
        "analysis_results": results
    }
