import os
import socket
import json
import threading
import queue
import time

WORKER_ID = os.getenv("WORKER_ID", "desconocido")
PUERTO = int(os.getenv("PUERTO", "0"))
POSICION_KM = float(os.getenv("POSICION_KM", "0"))
SEG_POR_KM = float(os.getenv("SEG_POR_KM", "0.5"))

hostname = socket.gethostname()
ip = socket.gethostbyname(hostname)

pedidos = queue.Queue()
entregando = False
entrega_lock = threading.Lock()
print_lock = threading.Lock()


def log(mensaje):
    with print_lock:
        print(mensaje, flush=True)


def repartidor():
    global entregando
    while True:
        pedido = pedidos.get()
        if pedido is None:
            break
        with entrega_lock:
            entregando = True
        destino = pedido.get("destino_km", POSICION_KM)
        distancia = round(abs(destino - POSICION_KM), 1)
        segundos = round(distancia * SEG_POR_KM, 1)
        log(
            f"[WORKER {WORKER_ID}] Pedido {pedido.get('id')} empieza entrega, distancia {distancia} km"
        )
        time.sleep(segundos)
        log(f"[WORKER {WORKER_ID}] Pedido {pedido.get('id')} entregado en {segundos} s")
        with entrega_lock:
            entregando = False


def carga_actual():
    with entrega_lock:
        e = entregando
    return pedidos.qsize() + (1 if e else 0)


def manejar_cliente(conn, addr):
    try:
        archivo = conn.makefile("r")
        linea = archivo.readline()
        if not linea:
            return

        try:
            mensaje = json.loads(linea.strip())
        except json.JSONDecodeError as exc:
            respuesta = {"ok": False, "error": "JSON inválido"}
            conn.sendall((json.dumps(respuesta) + "\n").encode("utf-8"))
            return

        tipo = mensaje.get("tipo")

        if tipo == "estado":
            respuesta = {
                "worker": WORKER_ID,
                "carga": carga_actual(),
                "posicion_km": POSICION_KM,
            }
            conn.sendall((json.dumps(respuesta) + "\n").encode("utf-8"))

        elif tipo == "pedido":
            pedido = mensaje.get("pedido", {})
            pedidos.put(pedido)
            log(
                f"[WORKER {WORKER_ID}] Pedido {pedido.get('id')} recibido. En cola: {pedidos.qsize()}"
            )
            respuesta = {
                "ok": True,
                "worker": WORKER_ID,
                "carga": carga_actual(),
            }
            conn.sendall((json.dumps(respuesta) + "\n").encode("utf-8"))

        else:
            respuesta = {"ok": False, "error": f"tipo desconocido: {tipo}"}
            conn.sendall((json.dumps(respuesta) + "\n").encode("utf-8"))

    except Exception as exc:
        try:
            respuesta = {"ok": False, "error": str(exc)}
            conn.sendall((json.dumps(respuesta) + "\n").encode("utf-8"))
        except Exception:
            pass
    finally:
        conn.close()


def main():
    hilo_repartidor = threading.Thread(target=repartidor, daemon=True)
    hilo_repartidor.start()

    log(
        f"[WORKER {WORKER_ID}] activo en {hostname} ({ip}) puerto {PUERTO}, posición km {POSICION_KM}"
    )

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", PUERTO))
    s.listen()
    while True:
        conn, addr = s.accept()
        t = threading.Thread(target=manejar_cliente, args=(conn, addr), daemon=True)
        t.start()


if __name__ == "__main__":
    main()
