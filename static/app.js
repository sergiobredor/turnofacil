// TurnoFácil · lógica del navegador

async function obtenerServicios() {
  const r = await fetch('/api/servicios');
  return r.json();
}

function pesos(valor) {
  return '$' + valor.toLocaleString('es-CO');
}

async function cargarServiciosEnLista() {
  const lista = document.getElementById('lista-servicios');
  for (const s of await obtenerServicios()) {
    const li = document.createElement('li');
    li.textContent = `${s.nombre} (${s.duracion_min} min) · ${pesos(s.precio)}`;
    lista.appendChild(li);
  }
}

// R3: se aceptan espacios y guiones; se validan solo los dígitos.
function normalizarTelefono(valor) {
  return valor.replace(/[\s-]/g, '');
}

function telefonoValido(valor) {
  return /^\d{10}$/.test(normalizarTelefono(valor));
}

async function cargarHorarios() {
  const fecha = document.getElementById('fecha').value;
  const servicio = document.getElementById('servicio').value;
  const selectHora = document.getElementById('hora');
  selectHora.innerHTML = '';
  if (!fecha || !servicio) return;
  const r = await fetch(`/api/disponibilidad?fecha=${fecha}&servicio_id=${servicio}`);
  const { horarios } = await r.json();
  if (horarios.length === 0) {
    const op = document.createElement('option');
    op.value = '';
    op.textContent = 'No hay horarios libres este día';
    selectHora.appendChild(op);
    return;
  }
  for (const h of horarios) {
    const op = document.createElement('option');
    op.value = h;
    op.textContent = h;
    selectHora.appendChild(op);
  }
}

async function iniciarFormulario() {
  const form = document.getElementById('form-reserva');
  const boton = document.getElementById('btn-reservar');
  const mensaje = document.getElementById('mensaje');
  const errorTel = document.getElementById('error-telefono');
  const select = document.getElementById('servicio');

  for (const s of await obtenerServicios()) {
    const op = document.createElement('option');
    op.value = s.id;
    op.textContent = `${s.nombre} · ${pesos(s.precio)}`;
    select.appendChild(op);
  }

  document.getElementById('fecha').addEventListener('change', cargarHorarios);
  select.addEventListener('change', cargarHorarios);

  form.addEventListener('input', () => {
    const tel = document.getElementById('telefono').value;
    const telOk = telefonoValido(tel);
    errorTel.textContent = tel && !telOk ? 'Escribe un celular de 10 dígitos (puedes usar espacios).' : '';
    boton.disabled = !(form.checkValidity() && telOk);
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    // Fecha y hora locales tal como las escogió la persona: sin convertir a UTC (corrige R1).
    const datos = {
      cliente: document.getElementById('cliente').value,
      telefono: normalizarTelefono(document.getElementById('telefono').value),
      servicio_id: Number(select.value),
      fecha: document.getElementById('fecha').value,
      hora: document.getElementById('hora').value,
    };
    const r = await fetch('/api/reservas', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos),
    });
    const cuerpo = await r.json();
    mensaje.textContent = r.ok
      ? `Listo: tu cita número ${cuerpo.id} de ${cuerpo.servicio} quedó para el ${cuerpo.fecha} a las ${cuerpo.hora}.`
      : `No se pudo reservar: ${cuerpo.detail}`;
    if (r.ok) cargarHorarios();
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
