
def build_decision(results: dict) -> dict:
    """
    Combina las predicciones de los modelos.

    Esta es una politica provisional, no un
    tercer modelo de inteligencia artificial.
    """

    phishing = results["phishing"]["prediction"]
    spam = results["spam"]["prediction"]

    if phishing not in (0, 1) or spam not in (0, 1):
        raise ValueError("Predicciones no validas")

    if phishing == 1:
        return {
            "category": "possible_threat",
            "label": "Posible amenaza",
            "explanation": (
                "El modelo de phishing identifico "
                "patrones asociados con mensajes fraudulentos."
            ),
            "indicators": [
                "Clasificacion positiva del modelo de phishing"
            ]
        }

    if spam == 1:
        return {
            "category": "spam",
            "label": "Spam",
            "explanation": (
                "El modelo de spam identifico "
                "caracteristicas de correo no deseado."
            ),
            "indicators": [
                "Clasificacion positiva del modelo de spam"
            ]
        }

    return {
        "category": "safe",
        "label": "Seguro",
        "explanation": (
            "Los modelos no identificaron patrones "
            "sospechosos suficientes para clasificar "
            "este mensaje como spam o phishing. "
            "Esto no garantiza que sea seguro."
        ),
        "indicators": []
    }
