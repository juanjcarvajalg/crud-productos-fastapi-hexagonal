
// ============================================
// CONFIGURACIÓN
// ============================================

const API_URL = "/productos/";

const formulario = document.getElementById("producto-form");

const campoId = document.getElementById("producto-id");
const campoNombre = document.getElementById("nombre");
const campoPrecio = document.getElementById("precio");
const campoStock = document.getElementById("stock");

const campoBuscarId = document.getElementById("buscar-id");

const botonGuardar = document.getElementById("btn-guardar");
const botonCancelar = document.getElementById("btn-cancelar");
const botonBuscar = document.getElementById("btn-buscar");
const botonMostrarTodos = document.getElementById("btn-mostrar-todos");

const tablaProductos = document.getElementById("productos-tabla");
const mensaje = document.getElementById("mensaje");


// ============================================
// FUNCIONES AUXILIARES
// ============================================

// Mostrar mensajes en pantalla
function mostrarMensaje(texto, tipo) {

    mensaje.textContent = texto;
    mensaje.className = `mensaje ${tipo}`;
}


// Limpiar mensajes
function limpiarMensaje() {

    mensaje.textContent = "";
    mensaje.className = "mensaje";
}


// Procesar respuestas HTTP
async function procesarRespuesta(respuesta) {

    if (respuesta.ok) {

        if (respuesta.status === 204) {
            return null;
        }

        return await respuesta.json();
    }

    let detalle = `Error HTTP ${respuesta.status}`;

    try {
        const error = await respuesta.json();

        if (error.detail) {
            detalle = error.detail;
        }

    } catch {
        // Se conserva el mensaje HTTP original
    }

    throw new Error(detalle);
}


// ============================================
// LISTAR TODOS LOS PRODUCTOS
// ============================================

async function listarProductos() {

    limpiarMensaje();

    try {

        const respuesta = await fetch(API_URL);

        const productos = await procesarRespuesta(respuesta);

        mostrarProductosEnTabla(productos);

        mostrarMensaje(
            `Se encontraron ${productos.length} productos.`,
            "exito"
        );

    } catch (error) {

        mostrarMensaje(
            `No fue posible listar los productos: ${error.message}`,
            "error"
        );
    }
}


// ============================================
// MOSTRAR PRODUCTOS EN LA TABLA
// ============================================

function mostrarProductosEnTabla(productos) {

    tablaProductos.replaceChildren();

    if (productos.length === 0) {

        const fila = document.createElement("tr");
        const celda = document.createElement("td");

        celda.colSpan = 5;
        celda.textContent = "No hay productos registrados.";

        fila.appendChild(celda);
        tablaProductos.appendChild(fila);

        return;
    }

    productos.forEach(producto => {

        const fila = document.createElement("tr");

        // ID
        const celdaId = document.createElement("td");
        celdaId.textContent = producto.id;

        // Nombre
        const celdaNombre = document.createElement("td");
        celdaNombre.textContent = producto.nombre;

        // Precio
        const celdaPrecio = document.createElement("td");
        celdaPrecio.textContent = Number(producto.precio).toFixed(2);

        // Stock
        const celdaStock = document.createElement("td");
        celdaStock.textContent = producto.stock;

        // Acciones
        const celdaAcciones = document.createElement("td");

        const botonEditar = document.createElement("button");

        botonEditar.textContent = "Editar";
        botonEditar.className = "edit";

        botonEditar.addEventListener("click", () => {
            cargarProductoEnFormulario(producto);
        });

        const botonEliminar = document.createElement("button");

        botonEliminar.textContent = "Eliminar";
        botonEliminar.className = "danger";

        botonEliminar.addEventListener("click", () => {
            eliminarProducto(producto.id);
        });

        celdaAcciones.appendChild(botonEditar);
        celdaAcciones.appendChild(botonEliminar);

        // Construir fila
        fila.appendChild(celdaId);
        fila.appendChild(celdaNombre);
        fila.appendChild(celdaPrecio);
        fila.appendChild(celdaStock);
        fila.appendChild(celdaAcciones);

        tablaProductos.appendChild(fila);
    });
}


// ============================================
// BUSCAR PRODUCTO POR ID
// ============================================

async function buscarProducto() {

    limpiarMensaje();

    const id = campoBuscarId.value.trim();

    if (!id || !Number.isInteger(Number(id)) || Number(id) <= 0) {

        mostrarMensaje(
            "Introduce un ID válido mayor que cero.",
            "error"
        );

        return;
    }

    try {

        const respuesta = await fetch(`${API_URL}${id}`);

        const producto = await procesarRespuesta(respuesta);

        mostrarProductosEnTabla([producto]);

        mostrarMensaje(
            `Producto con ID ${id} encontrado.`,
            "exito"
        );

    } catch (error) {

        mostrarProductosEnTabla([]);

        mostrarMensaje(
            `No fue posible encontrar el producto: ${error.message}`,
            "error"
        );
    }
}


// ============================================
// CREAR PRODUCTO
// ============================================

async function crearProducto(datos) {

    const respuesta = await fetch(API_URL, {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(datos)
    });

    return await procesarRespuesta(respuesta);
}


// ============================================
// ACTUALIZAR PRODUCTO
// ============================================

async function actualizarProducto(id, datos) {

    const respuesta = await fetch(`${API_URL}${id}`, {

        method: "PUT",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(datos)
    });

    return await procesarRespuesta(respuesta);
}


// ============================================
// ELIMINAR PRODUCTO
// ============================================

async function eliminarProducto(id) {

    const confirmar = confirm(
        `¿Estás seguro de eliminar el producto con ID ${id}?`
    );

    if (!confirmar) {
        return;
    }

    limpiarMensaje();

    try {

        const respuesta = await fetch(`${API_URL}${id}`, {
            method: "DELETE"
        });

        await procesarRespuesta(respuesta);

        mostrarMensaje(
            `Producto ${id} eliminado correctamente.`,
            "exito"
        );

        await listarProductos();

    } catch (error) {

        mostrarMensaje(
            `No fue posible eliminar el producto: ${error.message}`,
            "error"
        );
    }
}


// ============================================
// CARGAR PRODUCTO EN EL FORMULARIO
// ============================================

function cargarProductoEnFormulario(producto) {

    campoId.value = producto.id;
    campoNombre.value = producto.nombre;
    campoPrecio.value = producto.precio;
    campoStock.value = producto.stock;

    botonGuardar.textContent = "Actualizar producto";

    mostrarMensaje(
        `Editando el producto con ID ${producto.id}.`,
        "exito"
    );

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


// ============================================
// LIMPIAR FORMULARIO
// ============================================

function limpiarFormulario() {

    formulario.reset();

    campoId.value = "";

    botonGuardar.textContent = "Crear producto";

    limpiarMensaje();
}


// ============================================
// EVENTO: GUARDAR / ACTUALIZAR
// ============================================

formulario.addEventListener("submit", async (evento) => {

    evento.preventDefault();

    limpiarMensaje();

    const datos = {

        nombre: campoNombre.value.trim(),

        precio: campoPrecio.value,

        stock: Number(campoStock.value)
    };

    if (!datos.nombre) {

        mostrarMensaje(
            "El nombre del producto es obligatorio.",
            "error"
        );

        return;
    }

    if (
        datos.precio === "" ||
        !Number.isFinite(Number(datos.precio)) ||
        Number(datos.precio) <= 0
    ) {

        mostrarMensaje(
            "El precio debe ser mayor que cero.",
            "error"
        );

        return;
    }

    if (
        campoStock.value === "" ||
        !Number.isInteger(datos.stock) ||
        datos.stock < 0
    ) {

        mostrarMensaje(
            "El stock debe ser un número entero igual o mayor que cero.",
            "error"
        );

        return;
    }

    try {

        if (campoId.value) {

            const id = campoId.value;

            await actualizarProducto(id, datos);

            mostrarMensaje(
                `Producto ${id} actualizado correctamente.`,
                "exito"
            );

        } else {

            const producto = await crearProducto(datos);

            mostrarMensaje(
                `Producto creado correctamente. ID asignado: ${producto.id}.`,
                "exito"
            );
        }

        limpiarFormulario();

        await listarProductos();

    } catch (error) {

        mostrarMensaje(
            `No fue posible guardar el producto: ${error.message}`,
            "error"
        );
    }
});


// ============================================
// EVENTOS DE LOS BOTONES
// ============================================

botonCancelar.addEventListener("click", limpiarFormulario);

botonBuscar.addEventListener("click", buscarProducto);

botonMostrarTodos.addEventListener("click", () => {

    campoBuscarId.value = "";

    listarProductos();
});


// ============================================
// CARGA INICIAL DE PRODUCTOS
// ============================================

document.addEventListener("DOMContentLoaded", () => {

    listarProductos();

});
