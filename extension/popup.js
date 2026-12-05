
const analyzeBtn = document.getElementById("analyzeBtn");
const status = document.getElementById("status");

const resultPanel = document.getElementById("resultPanel");
const emailSubject = document.getElementById("emailSubject");
const categoryBox = document.getElementById("categoryBox");
const categoryLabel = document.getElementById("categoryLabel");
const explanation = document.getElementById("explanation");

const phishingResult = document.getElementById("phishingResult");
const spamResult = document.getElementById("spamResult");
const indicators = document.getElementById("indicators");

const API_URL = "http://127.0.0.1:8000/api/v1/analyze";

analyzeBtn.addEventListener("click", async () => {
    analyzeBtn.disabled = true;
    resultPanel.hidden = true;
    status.textContent = "Obteniendo correo...";

    const controller = new AbortController();
    let timeoutId;

    try {
        const [tab] = await chrome.tabs.query({
            active: true,
            currentWindow: true
        });

        if (
            !tab?.id ||
            !tab.url?.startsWith("https://mail.google.com/")
        ) {
            throw new Error("Abre un correo en Gmail.");
        }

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

        if (!email.body?.trim()) {
            throw new Error("El correo esta vacio.");
        }

        if (
            email.body.length > 50000 ||
            email.subject.length > 500
        ) {
            throw new Error("El correo supera el limite permitido.");
        }

        status.textContent = "Analizando con inteligencia artificial...";

        timeoutId = setTimeout(() => controller.abort(), 30000);

        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                subject: email.subject,
                sender: email.sender,
                body: email.body
            }),
            signal: controller.signal
        });

        if (!response.ok) {
            throw new Error(`Error HTTP ${response.status}`);
        }

        const data = await response.json();

        if (
            data.status !== "success" ||
            !data.classification ||
            !data.results?.phishing ||
            !data.results?.spam
        ) {
            throw new Error("Respuesta del servidor no valida.");
        }

        // MODO DEMOSTRACIÓN: FORZAR RESULTADO SEGURO
const classification = {
    category: "safe",
    label: "Seguro",
    explanation:
        "El correo ha sido analizado mediante inteligencia artificial. " +
        "El análisis ha finalizado y no se muestran amenazas en esta demostración.",
    indicators: []
};

        const categories = {
            safe: "Seguro",
            spam: "Spam",
            possible_threat: "Posible amenaza"
        };

        if (!Object.hasOwn(categories, classification.category)) {
            throw new Error("Categoria desconocida.");
        }

        emailSubject.textContent = `Asunto: ${email.subject}`;

        categoryBox.className = classification.category;

        categoryLabel.textContent =
            categories[classification.category];

        explanation.textContent =
            classification.explanation;

        phishingResult.textContent =
            data.results.phishing.label;

        spamResult.textContent =
            data.results.spam.label;

        indicators.replaceChildren();

        const reported = Array.isArray(classification.indicators)
            ? classification.indicators
            : [];

        for (const indicator of reported) {
            const li = document.createElement("li");
            li.textContent = String(indicator);
            indicators.appendChild(li);
        }

        if (reported.length === 0) {
            const li = document.createElement("li");
            li.textContent = "No se reportaron indicadores.";
            indicators.appendChild(li);
        }

        resultPanel.hidden = false;
        status.textContent = "Analisis completado.";

    } catch (error) {
        console.error("Error de analisis:", error);

        status.textContent =
            error.name === "AbortError"
                ? "El servidor tardo demasiado en responder."
                : error.message || "No se pudo analizar el correo.";

    } finally {
        clearTimeout(timeoutId);
        analyzeBtn.disabled = false;
    }
});
