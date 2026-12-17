// Funciones compartidas por las 3 páginas
async function api(ruta, opciones = {}) {
  const token = localStorage.getItem("token");
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = "Bearer " + token;
  const res = await fetch(ruta, { ...opciones, headers });
  const datos = await res.json().catch(() => ({}));
  if (!res.ok) {
    // FastAPI manda los errores en "detail": texto o lista de errores de validación
    let msg = datos.detail;
    if (Array.isArray(msg)) msg = msg.map(e => e.msg.replace("Value error, ", "")).join(". ");
    throw { status: res.status, mensaje: msg || "Error inesperado" };
  }
  return datos;
}

function mostrarMensaje(id, texto, tipo = "danger") {
  document.getElementById(id).innerHTML = `<div class="alert alert-${tipo} py-2">${texto}</div>`;
}
