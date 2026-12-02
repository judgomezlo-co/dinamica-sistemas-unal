function leerTextoPorId(elementId) {
    const elemento = document.getElementById(elementId);

    if (!elemento) {
        alert("No se encontró el contenido para leer.");
        return;
    }

    const texto = elemento.innerText.trim();

    if (!texto) {
        alert("No hay contenido disponible para leer.");
        return;
    }

    if (!("speechSynthesis" in window)) {
        alert("Tu navegador no soporta lectura por voz.");
        return;
    }

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(texto);

    const lang = document.documentElement.lang || "es";
    utterance.lang = lang === "en" ? "en-US" : "es-ES";
    utterance.rate = 0.95;
    utterance.pitch = 1;

    window.speechSynthesis.speak(utterance);
}

function detenerLectura() {
    if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
    }
}

console.log("VitaMayor cargado correctamente 🚀"); 