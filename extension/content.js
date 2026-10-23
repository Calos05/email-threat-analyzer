
(() => {
    if (window.location.hostname !== "mail.google.com") {
        return {
            success: false,
            error: "Abre Gmail para analizar un correo."
        };
    }

    // Obtener el asunto
    const subjectElement = document.querySelector("h2.hP");

    // Obtener los cuerpos visibles de los mensajes
    const bodies = [...document.querySelectorAll(".a3s")]
        .filter(element =>
            element.getClientRects().length > 0 &&
            element.innerText.trim().length > 0
        );

    if (!subjectElement || bodies.length !== 1) {
        return {
            success: false,
            error: "Abre un solo correo de Gmail para realizar la prueba."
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

    // Intentar localizar el remitente en el encabezado
    const messageContainer = bodies[0].closest(".adn");

    if (!messageContainer) {
        return {
            success: false,
            error: "No se pudo identificar el mensaje."
        };
    }

    const senderElement =
        messageContainer.querySelector(".gD[email]");

    if (!senderElement) {
        return {
            success: false,
            error: "No se pudo obtener el remitente."
        };
    }

    const sender = (
        senderElement.getAttribute("email") || ""
    ).trim();

    const emailPattern =
        /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/;

    if (
        !emailPattern.test(sender) ||
        sender.length > 320
    ) {
        return {
            success: false,
            error: "La direccion del remitente no es valida."
        };
    }

    return {
        success: true,
        subject,
        sender,
        body
    };
})();
