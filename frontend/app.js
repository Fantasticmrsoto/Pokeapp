// ===== Funciones compartidas por todas las páginas =====

// Hace una petición al backend agregando el token, y convierte los errores en mensajes legibles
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

// Agrega un botón de "ojo" a todos los campos de contraseña para mostrar u ocultar el texto
function agregarOjos() {
  document.querySelectorAll('input[type="password"]').forEach(input => {
    const grupo = document.createElement("div");
    grupo.className = "input-group " + input.className.replace("form-control", "").trim();
    input.className = "form-control";
    input.parentNode.insertBefore(grupo, input);
    grupo.appendChild(input);
    const boton = document.createElement("button");
    boton.type = "button";
    boton.className = "btn btn-outline-secondary";
    boton.title = "Mostrar u ocultar contraseña";
    boton.textContent = "👁";
    boton.onclick = () => {
      const oculto = input.type === "password";
      input.type = oculto ? "text" : "password";
      boton.textContent = oculto ? "🙈" : "👁";
    };
    grupo.appendChild(boton);
  });
}

// Reglas de contraseña segura (las mismas que valida el backend)
const REGLAS_PASSWORD = [
  { texto: "Mínimo 8 caracteres", ok: p => p.length >= 8 },
  { texto: "Una letra mayúscula", ok: p => /[A-Z]/.test(p) },
  { texto: "Una letra minúscula", ok: p => /[a-z]/.test(p) },
  { texto: "Un número", ok: p => /\d/.test(p) },
];

// Muestra en vivo qué reglas cumple la contraseña. Devuelve true si cumple todas
function revisarPassword(password, idLista) {
  let todas = true;
  document.getElementById(idLista).innerHTML = REGLAS_PASSWORD.map(r => {
    const ok = r.ok(password);
    if (!ok) todas = false;
    return `<li class="${ok ? "text-success" : "text-muted"}">${ok ? "✔" : "○"} ${r.texto}</li>`;
  }).join("");
  return todas;
}

// Colores y nombres en español de los tipos de Pokémon
const TIPOS = {
  normal: ["Normal", "#A8A77A"], fire: ["Fuego", "#EE8130"], water: ["Agua", "#6390F0"],
  grass: ["Planta", "#7AC74C"], electric: ["Eléctrico", "#F7D02C"], ice: ["Hielo", "#96D9D6"],
  fighting: ["Lucha", "#C22E28"], poison: ["Veneno", "#A33EA1"], ground: ["Tierra", "#E2BF65"],
  flying: ["Volador", "#A98FF3"], psychic: ["Psíquico", "#F95587"], bug: ["Bicho", "#A6B91A"],
  rock: ["Roca", "#B6A136"], ghost: ["Fantasma", "#735797"], dragon: ["Dragón", "#6F35FC"],
  dark: ["Siniestro", "#705746"], steel: ["Acero", "#B7B7CE"], fairy: ["Hada", "#D685AD"],
};

function badgeTipo(tipo) {
  const [nombre, color] = TIPOS[tipo] || [tipo, "#777"];
  return `<span class="badge me-1" style="background:${color}">${nombre}</span>`;
}

const NOMBRES_STATS = {
  hp: "PS", attack: "Ataque", defense: "Defensa",
  "special-attack": "At. Especial", "special-defense": "Def. Especial", speed: "Velocidad",
};

function cerrarSesion() {
  localStorage.removeItem("token");
  location.href = "index.html";
}
