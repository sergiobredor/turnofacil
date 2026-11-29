def test_lista_los_tres_servicios(cliente):
    r = cliente.get("/api/servicios")
    assert r.status_code == 200
    assert [s["nombre"] for s in r.json()] == ["Corte", "Barba", "Corte + barba"]
