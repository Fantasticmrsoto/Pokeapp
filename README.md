# PokeApp: Login + PokéAPI con FastAPI

Aplicación web con registro e inicio de sesión de usuarios (backend en FastAPI) que, después del login, permite buscar Pokémon en tiempo real usando la [PokéAPI](https://pokeapi.co/) y guardar favoritos.

## Estructura

```
pokeapp/
├── main.py              # Crea la app, registra los routers y sirve el frontend
├── config.py            # Lee la configuración del archivo .env
├── database.py          # Conexión a SQLite y creación de tablas (usuarios, favoritos)
├── schemas.py           # Validaciones con Pydantic
├── seguridad.py         # Hash de contraseñas y tokens JWT
├── routers/
│   ├── usuarios.py      # Registro, login, perfil, editar perfil, cambiar contraseña
│   ├── pokemon.py       # Búsqueda y detalle de Pokémon (con caché)
│   └── favoritos.py     # Favoritos de cada usuario
├── tests/               # Pruebas automáticas con pytest
├── frontend/            # index.html (login), registro.html, inicio.html, perfil.html, app.js
├── .env.example         # Plantilla de configuración
└── requirements.txt
```

## Instalación

```bash
py -m pip install -r requirements.txt
```

Copia `.env.example` como `.env` y pon una clave secreta larga en `SECRET_KEY`. Si no existe `.env`, la app funciona igual con una clave temporal, pero las sesiones se cierran cada vez que se reinicia el servidor.

## Cómo correrla

```bash
py -m uvicorn main:app --reload
```

Abre http://127.0.0.1:8000 (la documentación de la API está en http://127.0.0.1:8000/docs).

## Pruebas

```bash
py -m pytest -v
```

Las pruebas usan una base de datos temporal y respuestas simuladas de PokéAPI, así que no necesitan internet ni tocan tus datos.

## Endpoints

| Método | Ruta | Protegida | Descripción |
|---|---|---|---|
| POST | `/api/registro` | No | Registra un usuario |
| POST | `/api/login` | No | Valida credenciales y devuelve un token JWT |
| GET | `/api/perfil` | Sí | Datos del usuario que inició sesión |
| PUT | `/api/perfil` | Sí | Edita nombre y apellido |
| PUT | `/api/perfil/password` | Sí | Cambia la contraseña (pide la actual) |
| GET | `/api/pokemon/buscar?q=` | Sí | Busca Pokémon cuyo nombre contenga el texto |
| GET | `/api/pokemon/tipo/{tipo}` | Sí | Pokémon de un tipo (fire, water, grass...) |
| GET | `/api/pokemon/{nombre}` | Sí | Detalle de un Pokémon (imagen, tipos, estadísticas) |
| GET | `/api/favoritos` | Sí | Lista los favoritos del usuario |
| POST | `/api/favoritos` | Sí | Agrega un favorito (se valida que exista en PokéAPI) |
| DELETE | `/api/favoritos/{nombre}` | Sí | Quita un favorito |

## Validaciones

- Nombre y apellido: obligatorios, de 2 a 50 caracteres.
- Correo con formato válido y no duplicado, sin importar mayúsculas (409 si ya existe).
- Contraseña de mínimo 8 caracteres, con al menos una mayúscula, una minúscula y un número, y debe coincidir con la confirmación (422 si no).
- Las contraseñas se guardan cifradas (PBKDF2 con sal), nunca en texto plano.
- Login incorrecto responde 401; las rutas protegidas sin token o con token vencido también responden 401.
- Cambio de contraseña: la actual debe ser correcta (400) y la nueva distinta a la actual.
- Favoritos: no se repiten (409), el Pokémon debe existir (404) y cada usuario solo ve los suyos.
- Si PokéAPI no responde, el backend devuelve 502. Los Pokémon consultados se guardan en caché durante 1 hora.

## Frontend

- **Login y registro** con botón para mostrar u ocultar la contraseña.
- **Validación en vivo en el registro:** muestra qué reglas de la contraseña se cumplen, avisa si las contraseñas no coinciden o el correo no es válido, y el botón solo se activa cuando todo está correcto.
- **Vista principal:** buscador en tiempo real, filtro por tipo con los colores de cada tipo, detalle con barras de estadísticas y sección "Mis favoritos" (se agregan o quitan con la estrella ☆/⭐).
- **Mi perfil:** editar nombre y apellido, y cambiar la contraseña con la misma validación en vivo.
- Todas las páginas internas regresan al login si no hay sesión.
