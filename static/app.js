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

function telefonoValido(valor) {
  return /^\d{10}$/.test(valor);
}

async function iniciarFormulario() {
  const form = document.getElementById('form-reserva');
  const boton = document.getElementById('btn-reservar');
  const mensaje = document.getElementById('mensaje');
  const select = document.getElementById('servicio');

  for (const s of await obtenerServicios()) {
    const op = document.createElement('option');
    op.value = s.id;
    op.textContent = s.nombre;
    select.appendChild(op);
  }

  form.addEventListener('input', () => {
    const tel = document.getElementById('telefono').value;
    boton.disabled = !(form.checkValidity() && telefonoValido(tel));
  });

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
