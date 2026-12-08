
// ============================================
// CONFIGURACIÓN
// ============================================

const URL_USUARIOS = "/usuarios";

const CLAVE_TOKEN = "token";
const CLAVE_EMAIL = "email";


// ============================================
// ELEMENTOS DE LA PÁGINA
// ============================================

const panelLogin = document.getElementById("panel-login");
const appContenido = document.getElementById("app-contenido");
const barraSesion = document.getElementById("barra-sesion");

const sesionUsuario = document.getElementById("sesion-usuario");
const sesionRol = document.getElementById("sesion-rol");

const mensajeLogin = document.getElementById("mensaje-login");

const formLogin = document.getElementById("form-login");
const formRegistro = document.getElementById("form-registro");

const tabLogin = document.getElementById("tab-login");
const tabRegistro = document.getElementById("tab-registro");

const botonSalir = document.getElementById("btn-salir");


// ============================================
// SESIÓN: GUARDAR, LEER Y BORRAR
// ============================================

function guardarSesion(token, email) {

    localStorage.setItem(CLAVE_TOKEN, token);
    localStorage.setItem(CLAVE_EMAIL, email);
}


function obtenerToken() {

    return localStorage.getItem(CLAVE_TOKEN);
}


function cerrarSesion() {

    localStorage.removeItem(CLAVE_TOKEN);
    localStorage.removeItem(CLAVE_EMAIL);
}


// Lee el contenido del JWT (sub, rol, exp)
function decodificarToken(token) {

    try {

        const partes = token.split(".");

        if (partes.length !== 3) {
            return null;
        }

        const base64 = partes[1]
            .replace(/-/g, "+")
            .replace(/_/g, "/");

        const relleno = "=".repeat((4 - (base64.length % 4)) % 4);

        return JSON.parse(atob(base64 + relleno));

    } catch {

        return null;
    }
}


// Devuelve los datos de la sesión o null si no es válida
function obtenerSesion() {

    const token = obtenerToken();

    if (!token) {
        return null;
    }

    const datos = decodificarToken(token);

    if (!datos || !datos.exp) {
        return null;
    }

    // El claim exp se expresa en segundos
    if (datos.exp * 1000 <= Date.now()) {
        cerrarSesion();
        return null;
    }

    return {
        token: token,
        email: localStorage.getItem(CLAVE_EMAIL) || "",
        rol: datos.rol || "CONSULTA"
    };
}


function sesionValida() {

    return obtenerSesion() !== null;
}


// ============================================
// MENSAJES
// ============================================

function mostrarMensajeLogin(texto, tipo) {

    mensajeLogin.textContent = texto;
    mensajeLogin.className = `mensaje ${tipo}`;
}


function limpiarMensajeLogin() {

    mensajeLogin.textContent = "";
    mensajeLogin.className = "mensaje";
}


// Extrae el mensaje de error de una respuesta de la API
function extraerDetalle(datos, estado) {

    if (!datos) {
        return `Error HTTP ${estado}`;
    }

    if (typeof datos.detail === "string") {
        return datos.detail;
    }

    if (Array.isArray(datos.detail) && datos.detail.length > 0) {

        return datos.detail
            .map(error => error.msg || "Dato inválido")
            .join(". ");
    }

    return `Error HTTP ${estado}`;
}


// Lee el cuerpo JSON sin fallar si viene vacío
async function leerJson(respuesta) {

    try {

        return await respuesta.json();

    } catch {

        return null;
    }
}


// ============================================
// MOSTRAR LOGIN O APLICACIÓN
// ============================================

function mostrarLogin(texto, tipo) {

    panelLogin.classList.remove("oculto");
    appContenido.classList.add("oculto");
    barraSesion.classList.add("oculto");

    // Deja el formulario de productos limpio para la próxima sesión
    if (typeof limpiarFormulario === "function") {
        limpiarFormulario();
    }

    if (texto) {
        mostrarMensajeLogin(texto, tipo || "error");
    }
}


function mostrarApp() {

    const sesion = obtenerSesion();

    if (!sesion) {
        mostrarLogin();
        return;
    }

    panelLogin.classList.add("oculto");
    appContenido.classList.remove("oculto");
    barraSesion.classList.remove("oculto");

    sesionUsuario.textContent = sesion.email || "Usuario";
    sesionRol.textContent = sesion.rol;

    aplicarPermisos(sesion.rol);

    if (typeof listarProductos === "function") {
        listarProductos();
    }
}


// Oculta las acciones de escritura para el rol CONSULTA
function aplicarPermisos(rol) {

    const panelFormulario = document.getElementById("panel-formulario");
    const avisoRol = document.getElementById("aviso-rol");

    if (rol === "ADMIN") {

        panelFormulario.classList.remove("oculto");

        avisoRol.textContent = "";
        avisoRol.className = "mensaje";

    } else {

        panelFormulario.classList.add("oculto");

        avisoRol.textContent =
            "Tu cuenta es de solo lectura. " +
            "Un administrador debe cambiar tu rol para crear o modificar productos.";

        avisoRol.className = "mensaje info";
    }
}


// ============================================
// PETICIONES CON TOKEN
// ============================================

async function fetchAutenticado(url, opciones) {

    const sesion = obtenerSesion();

    if (!sesion) {

        mostrarLogin("Debes iniciar sesión para continuar.", "error");

        throw new Error("No hay una sesión activa.");
    }

    const configuracion = opciones || {};

    const cabeceras = {
        ...(configuracion.headers || {}),
        "Authorization": `Bearer ${sesion.token}`
    };

    const respuesta = await fetch(url, {
        ...configuracion,
        headers: cabeceras
    });

    if (respuesta.status === 401) {

        cerrarSesion();

        mostrarLogin(
            "La sesión caducó. Vuelve a iniciar sesión.",
            "error"
        );

        throw new Error("Sesión caducada.");
    }

    return respuesta;
}


// ============================================
// REGISTRO Y LOGIN
// ============================================

async function registrarUsuario(nombre, email, password) {

    const respuesta = await fetch(`${URL_USUARIOS}/registro`, {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            nombre: nombre,
            email: email,
            password: password
        })
    });

    const datos = await leerJson(respuesta);

    if (!respuesta.ok) {
        throw new Error(extraerDetalle(datos, respuesta.status));
    }

    return datos;
}


async function iniciarSesion(email, password) {

    const respuesta = await fetch(`${URL_USUARIOS}/login`, {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            email: email,
            password: password
        })
    });

    const datos = await leerJson(respuesta);

    if (!respuesta.ok) {
        throw new Error(extraerDetalle(datos, respuesta.status));
    }

    guardarSesion(datos.access_token, email);

    return datos;
}


// ============================================
// PESTAÑAS
// ============================================

function activarTab(mostrarRegistro) {

    tabLogin.classList.toggle("activo", !mostrarRegistro);
    tabRegistro.classList.toggle("activo", mostrarRegistro);

    formLogin.classList.toggle("oculto", mostrarRegistro);
    formRegistro.classList.toggle("oculto", !mostrarRegistro);

    limpiarMensajeLogin();
}


// ============================================
// EVENTO: INICIAR SESIÓN
// ============================================

formLogin.addEventListener("submit", async (evento) => {

    evento.preventDefault();

    limpiarMensajeLogin();

    const email = document.getElementById("login-email").value.trim();
    const password = document.getElementById("login-password").value;

    if (!email || !password) {

        mostrarMensajeLogin(
            "Completa el email y la contraseña.",
            "error"
        );

        return;
    }

    try {

        await iniciarSesion(email, password);

        formLogin.reset();

        mostrarApp();

    } catch (error) {

        mostrarMensajeLogin(error.message, "error");
    }
});


// ============================================
// EVENTO: CREAR CUENTA
// ============================================

formRegistro.addEventListener("submit", async (evento) => {

    evento.preventDefault();

    limpiarMensajeLogin();

    const nombre = document.getElementById("registro-nombre").value.trim();
    const email = document.getElementById("registro-email").value.trim();
    const password = document.getElementById("registro-password").value;
    const confirmar = document.getElementById("registro-confirmar").value;

    if (!nombre || !email) {

        mostrarMensajeLogin(
            "Completa el nombre y el email.",
            "error"
        );

        return;
    }

    if (password.length < 12) {

        mostrarMensajeLogin(
            "La contraseña debe tener al menos 12 caracteres.",
            "error"
        );

        return;
    }

    if (password !== confirmar) {

        mostrarMensajeLogin(
            "Las contraseñas no coinciden.",
            "error"
        );

        return;
    }

    try {

        await registrarUsuario(nombre, email, password);

    } catch (error) {

        mostrarMensajeLogin(error.message, "error");

        return;
    }

    // La cuenta ya existe: se inicia sesión automáticamente
    try {

        await iniciarSesion(email, password);

        formRegistro.reset();

        activarTab(false);

        mostrarApp();

    } catch (error) {

        activarTab(false);

        mostrarMensajeLogin(
            `Cuenta creada. Inicia sesión manualmente: ${error.message}`,
            "error"
        );
    }
});


// ============================================
// EVENTO: CERRAR SESIÓN
// ============================================

botonSalir.addEventListener("click", () => {

    cerrarSesion();

    formLogin.reset();
    formRegistro.reset();

    activarTab(false);

    const tabla = document.getElementById("productos-tabla");
    const mensaje = document.getElementById("mensaje");

    if (tabla) {
        tabla.replaceChildren();
    }

    if (mensaje) {
        mensaje.textContent = "";
        mensaje.className = "mensaje";
    }

    mostrarLogin("Has cerrado sesión.", "exito");
});


// ============================================
// PESTAÑAS
// ============================================

tabLogin.addEventListener("click", () => activarTab(false));
tabRegistro.addEventListener("click", () => activarTab(true));


// ============================================
// CARGA INICIAL
// ============================================

document.addEventListener("DOMContentLoaded", () => {

    activarTab(false);

    if (sesionValida()) {
        mostrarApp();
    } else {
        mostrarLogin();
    }
});
