# Sonrisa Imperial — Landing page

Landing page de una página para la **Clínica Dental Sonrisa Imperial**, enfocada en un
único objetivo de conversión: **que el visitante agende una cita**.

## Estructura

```
index.html            # Toda la página (header, hero, servicios, equipo, FAQ, footer)
assets/css/styles.css # Estilos (tema navy + dorado, responsive)
assets/js/main.js     # Menú móvil, animaciones al scroll y validación del formulario
```

## Secciones

1. **Hero** — propuesta de valor + CTA principal "Agendar mi cita" y teléfono directo.
2. **Franja de confianza** — certificaciones y seguros aceptados.
3. **Servicios** — 6 tratamientos con precio de referencia.
4. **Cómo trabajamos** — proceso en 3 pasos + lista de diferenciadores.
5. **Equipo** — especialistas con cédula profesional.
6. **Opiniones** — testimonios de pacientes.
7. **Agendar** — datos de contacto y el formulario de cita (CTA central).
8. **Preguntas frecuentes** — objeciones previas al agendamiento.
9. **CTA final + footer** y botón flotante de WhatsApp.

## Formulario de cita

El sitio es estático, así que no hay backend. Al enviar, el formulario:

1. valida los campos en el navegador (nombre, teléfono de 10 dígitos, motivo,
   fecha no pasada y no domingo, horario y aceptación del aviso de privacidad);
2. arma un mensaje con los datos y abre **WhatsApp** (`wa.me`) listo para enviar;
3. muestra una confirmación en pantalla.

### Conectar un backend real

Si más adelante se quiere guardar la cita en un CRM o enviarla por correo,
sustituye el bloque `window.open(url, ...)` en `assets/js/main.js` por un `fetch`
al endpoint correspondiente:

```js
await fetch("/api/citas", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(datos)
});
```

## Datos por personalizar

Son de ejemplo y deben reemplazarse por los reales antes de publicar:

- Teléfono / WhatsApp: `55 1234 5678` (`WHATSAPP` en `assets/js/main.js` y los
  enlaces `tel:` / `wa.me` en `index.html`).
- Dirección, horarios y correo `citas@sonrisaimperial.mx`.
- Nombres, cédulas del equipo, precios, testimonios y logos de convenios.

## Ver la página

Abre `index.html` en el navegador, o sirve la carpeta:

```bash
python3 -m http.server 8000
# http://localhost:8000
```

## Notas técnicas

- Sin dependencias ni build: HTML, CSS y JS puros.
- Tipografías desde Google Fonts (`Cormorant Garamond` + `Inter`).
- Responsive con menú hamburguesa en móvil.
- Accesibilidad: skip link, `aria-*` en menú y formulario, foco visible,
  y respeto a `prefers-reduced-motion`.

---

# Pronóstico de partidos (`pronosticos/index.html`)

App de una sola página (sin dependencias) que estima resultados deportivos a partir de
partidos anteriores:

- **Fútbol (goles):** modelo de Poisson con fuerza de ataque/defensa por equipo y ventaja de local.
  Muestra 1·X·2, matriz de marcadores, marcadores más probables, más de 2.5 y ambos marcan.
- **Baloncesto (puntos):** ratings ofensivos/defensivos y margen con distribución normal.
- Los partidos recientes pesan más; se pueden añadir, borrar o importar en CSV
  (`Local,Visitante,MarcadorL,MarcadorV`). Los datos se guardan en el navegador.
- Incluye clasificación y una prueba hacia adelante del acierto del modelo.
