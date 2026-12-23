def procesador_main(queue, pendientes):
    while True:
        data = queue.get()

        if data is None:
            print("[PROCESADOR] Fin")
            break

        destino = data.get("destino_km")
        if destino is None or not (0 <= destino <= 20):
            print(f"[PROCESADOR] Pedido descartado: destino_km fuera de rango: {data}")
            continue

        data["estado"] = "pendiente"
        pendientes.append(data)
        print(f"[PROCESADOR] Pedido listo: {data}")
