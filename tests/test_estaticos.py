def test_r1_reservar_pide_app_js_con_version(cliente):
    """Sin versión, un navegador con el app.js viejo guardado manda la hora en UTC (R1)."""
    pagina = cliente.get("/reservar.html").text
    assert 'src="app.js?v=' in pagina
