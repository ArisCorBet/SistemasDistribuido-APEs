import time
import random


def productor_main(queue, total=None, intervalo=1.0, semilla=None):
    contador = 0
    id_pedido = 1
    rng = random.Random(semilla)

    while True:
        if total is not None and contador >= total:
            queue.put(None)
            break

        pedido = {
            "id": id_pedido,
            "destino_km": round(rng.uniform(0, 20), 1),
            "timestamp": time.time(),
        }
        print(f"[PRODUCTOR] Pedido generado: {pedido}")
        queue.put(pedido)

        contador += 1
        id_pedido += 1
        time.sleep(intervalo)
