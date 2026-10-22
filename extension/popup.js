
const analyzeBtn = document.getElementById("analyzeBtn");
const status = document.getElementById("status");

const API_URL = "http://127.0.0.1:8000/api/v1/analyze";

analyzeBtn.addEventListener("click", async () => {
    analyzeBtn.disabled = true;
    status.textContent = "Conectando con el servidor...";

    const testEmail = {
        subject: "Correo de prueba",
        sender: "ejemplo@dominio.test",
        body: "Este es un mensaje de prueba para verificar la comunicación."
    };

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(testEmail)
        });

        if (!response.ok) {
            throw new Error(`Error HTTP: ${response.status}`);
        }

        const result = await response.json();

        status.textContent = result.message;

    } catch (error) {
        console.error("Error de conexión:", error);
        status.textContent =
            "No se pudo conectar con el backend. Verifica que FastAPI esté ejecutándose.";
    } finally {
        analyzeBtn.disabled = false;
    }
});
