// TurnoFácil · lógica del navegador

async function obtenerServicios() {
  const r = await fetch('/api/servicios');
  return r.json();
}

async function cargarServiciosEnLista() {
  const lista = document.getElementById('lista-servicios');
  for (const s of await obtenerServicios()) {
    const li = document.createElement('li');
    li.textContent = `${s.nombre} (${s.duracion_min} min)`;
    lista.appendChild(li);
  }
}

// Acepta el celular con espacios o guiones, como 300 123 4567 o 300-123-4567 (R3).
function telefonoValido(valor) {
  return /^\d{10}$/.test(valor.replace(/[\s-]/g, ''));
}

const AVISO_TELEFONO = 'Escribe tu celular con 10 números, por ejemplo 300 123 4567.';

const DIAS_MAX_ANTICIPACION = 30;
const SIN_HORAS = 'Ese día no atendemos o no quedan horas libres.';

// Hoy en Bogotá (AAAA-MM-DD), sin depender de la zona horaria del celular (R1).
function hoyEnBogota() {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Bogota' }).format(new Date());
}

function sumarDias(fechaIso, dias) {
  const d = new Date(`${fechaIso}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + dias);
  return d.toISOString().slice(0, 10);
}

function limitarFechas() {
  const fecha = document.getElementById('fecha');
  fecha.min = hoyEnBogota();
  fecha.max = sumarDias(fecha.min, DIAS_MAX_ANTICIPACION);
}

function mostrarAvisoHoras(texto) {
  const aviso = document.getElementById('aviso-horas');
  aviso.textContent = texto;
  aviso.hidden = !texto;
}

function llenarHoras(horas, textoVacio) {
  const lista = document.getElementById('hora');
  lista.replaceChildren(new Option(horas.length ? 'Escoge la hora' : textoVacio, ''));
  for (const h of horas) lista.add(new Option(h, h));
}

// Evita que una respuesta lenta de una consulta anterior pise la más reciente.
let consultaDeHoras = 0;

async function cargarHoras() {
  const fecha = document.getElementById('fecha').value;
  const servicio = document.getElementById('servicio').value;
  const consulta = ++consultaDeHoras;
  mostrarAvisoHoras('');
  if (!fecha || !servicio) {
    llenarHoras([], 'Escoge primero el día');
    return;
  }
  llenarHoras([], 'Buscando horas…');
  try {
    const r = await fetch(`/api/horarios?fecha=${encodeURIComponent(fecha)}&servicio_id=${encodeURIComponent(servicio)}`);
    const cuerpo = await r.json();
    if (consulta !== consultaDeHoras) return;
    if (r.ok) {
      llenarHoras(cuerpo.horas, 'No hay horas libres');
      if (!cuerpo.horas.length) mostrarAvisoHoras(SIN_HORAS);
    } else {
      llenarHoras([], 'No hay horas libres');
      const detalle = r.status === 422 && typeof cuerpo.detail === 'string' ? cuerpo.detail : null;
      mostrarAvisoHoras(detalle ?? 'No pudimos cargar las horas. Intenta de nuevo.');
    }
  } catch {
    if (consulta !== consultaDeHoras) return;
    llenarHoras([], 'No hay horas libres');
    mostrarAvisoHoras('No pudimos cargar las horas. Intenta de nuevo.');
  }
}

async function iniciarFormulario() {
  const form = document.getElementById('form-reserva');
  const mensaje = document.getElementById('mensaje');
  const select = document.getElementById('servicio');
  const telefono = document.getElementById('telefono');

  for (const s of await obtenerServicios()) {
    const op = document.createElement('option');
    op.value = s.id;
    op.textContent = s.nombre;
    select.appendChild(op);
  }

  // El botón queda siempre activo. Al enviar, el navegador señala el campo que falta
  // o está mal, con este mensaje si es el celular (R3).
  const revisarTelefono = () => {
    telefono.setCustomValidity(telefono.value && !telefonoValido(telefono.value) ? AVISO_TELEFONO : '');
  };

  limitarFechas();
  telefono.addEventListener('input', revisarTelefono);
  document.getElementById('fecha').addEventListener('change', cargarHoras);
  select.addEventListener('change', cargarHoras);

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const fecha = document.getElementById('fecha').value;
    const hora = document.getElementById('hora').value;
    const datos = {
      cliente: document.getElementById('cliente').value,
      telefono: document.getElementById('telefono').value,
      servicio_id: Number(select.value),
      // Hora de la barbería (Bogotá), tal como la escoge el cliente; sin pasarla a UTC (R1).
      inicio: `${fecha}T${hora}:00`,
    };
    const r = await fetch('/api/reservas', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos),
    });
    const cuerpo = await r.json();
    mensaje.textContent = r.ok
      ? `Listo: tu cita de ${cuerpo.servicio} quedó para el ${cuerpo.fecha} a las ${cuerpo.hora}.`
      : `No se pudo reservar: ${cuerpo.detail}`;
    // Si otra persona tomó la última silla, la lista debe dejar de ofrecer esa hora.
    if (!r.ok) await cargarHoras();
  });
}

function iniciarAgenda() {
  document.getElementById('form-agenda').addEventListener('submit', async (e) => {
    e.preventDefault();
    const clave = encodeURIComponent(document.getElementById('clave').value);
    const tel = encodeURIComponent(document.getElementById('buscar-telefono').value);
    const r = await fetch(`/api/admin/reservas?clave=${clave}&telefono=${tel}`);
    const citas = r.ok ? await r.json() : [];
    let filas = '';
    for (const c of citas) {
      filas += `<tr><td>${c.fecha}</td><td>${c.hora}</td><td>${c.cliente}</td><td>${c.servicio}</td><td>${c.estado}</td></tr>`;
    }
    document.getElementById('tabla-agenda').innerHTML = filas;
  });
}
