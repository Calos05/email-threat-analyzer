
const analyzeBtn = document.getElementById("analyzeBtn");
const status = document.getElementById("status");

const API_URL = "http://127.0.0.1:8000/api/v1/analyze";

status.style.whiteSpace = "pre-line";

analyzeBtn.addEventListener("click", async () => {
    analyzeBtn.disabled = true;
    status.textContent = "Obteniendo correo de Gmail...";

    let timeoutId;

    try {
        // Identificar la pestaña activa
        const [tab] = await chrome.tabs.query({
            active: true,
            currentWindow: true
        });

        if (!tab?.id || !tab.url?.startsWith(
            "https://mail.google.com/"
        )) {
            throw new Error(
                "Abre un correo en Gmail para analizarlo."
            );
        }

        // Leer el correo abierto
        const execution = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            files: ["content.js"]
        });

        const email = execution[0]?.result;

        if (!email?.success) {
            throw new Error(
                email?.error || "No se pudo leer el correo."
            );
        }

        // Validar los datos antes de enviarlos
        if (!email.body?.trim()) {
            throw new Error("El correo no tiene contenido.");
        }

        if (email.body.length > 50000) {
            throw new Error(
                "El correo supera el limite de 50000 caracteres."
            );
        }

        if (email.subject.length > 500) {
            throw new Error("El asunto es demasiado largo.");
        }

        status.textContent = "Analizando correo con IA...";

        // Evitar solicitudes que permanezcan pendientes
        const controller = new AbortController();

        timeoutId = setTimeout(() => {
            controller.abort();
        }, 30000);

        // Enviar al backend local
        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                subject: email.subject,
                sender: "",
                body: email.body
            }),
            signal: controller.signal
        });

        if (!response.ok) {
            throw new Error(
                `Error del servidor: HTTP ${response.status}`
            );
        }

        const result = await response.json();

        if (
            result.status !== "success" ||
            !result.results?.phishing ||
            !result.results?.spam
        ) {
            throw new Error(
                "El servidor devolvio una respuesta inesperada."
            );
        }

        const phishing = result.results.phishing.label;
        const spam = result.results.spam.label;

        status.textContent =
            "Analisis completado\n\n" +
            `Asunto: ${email.subject}\n\n` +
            `Deteccion de phishing: ${phishing}\n` +
            `Deteccion de spam: ${spam}\n\n` +
            "Resultados automatizados. " +
            "No garantizan que el correo sea seguro.";

    } catch (error) {
        console.error("Error de analisis:", error);

        if (error.name === "AbortError") {
            status.textContent =
                "El servidor tardo demasiado en responder.";
        } else {
            status.textContent =
                error.message ||
                "No se pudo completar el analisis.";
        }

    } finally {
        clearTimeout(timeoutId);
        analyzeBtn.disabled = false;
    }
});
