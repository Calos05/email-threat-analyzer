
(() => {
    // Comprobar que estamos en Gmail
    if (window.location.hostname !== "mail.google.com") {
        return {
            success: false,
            error: "Abre Gmail para analizar un correo."
        };
    }

    // Obtener el asunto del mensaje
    const subjectElement = document.querySelector("h2.hP");

    // Buscar cuerpos de correos visibles
    const bodies = [...document.querySelectorAll(".a3s")].filter(
        element =>
            element.getClientRects().length > 0 &&
            element.innerText.trim().length > 0
    );

    if (!subjectElement || bodies.length !== 1) {
        return {
            success: false,
            error:
                "Abre un solo correo de Gmail para realizar la prueba."
        };
    }

    const subject = subjectElement.innerText.trim();
    const body = bodies[0].innerText.trim();

    if (!subject || !body) {
        return {
            success: false,
            error: "No se pudo obtener el contenido del correo."
        };
    }

    return {
        success: true,
        subject: subject,
        body: body
    };
})();
