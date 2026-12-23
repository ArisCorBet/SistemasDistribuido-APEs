import os
import sys
import csv
import json
import socket
import time
import argparse
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, "cliente_system"))
sys.path.append(os.path.join(BASE_DIR, "gateway-system"))

from ipc_system.main import iniciar_ipc
from agente_ia import decidir_ia, decidir_reglas

# Workers disponibles. Con computadoras reales solo se cambian las IP.
WORKERS = {
    "7001": ("172.30.0.11", 7001),
    "7002": ("172.30.0.12", 7002),
}

TIMEOUT = 2

OLLAMA_URL = "http://localhost:11434/api/chat"
MODELO = "qwen2.5:7b"


def consultar_estados():
    """Pide el estado a cada worker y devuelve solo los que respondieron."""
    estados = {}
    for wid, (ip, puerto) in WORKERS.items():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(TIMEOUT)
            s.connect((ip, puerto))
            archivo = s.makefile("r")
            s.sendall((json.dumps({"tipo": "estado"}) + "\n").encode("utf-8"))
            linea = archivo.readline()
            s.close()
            if not linea:
                print(f"[GATEWAY] Worker {wid} no disponible")
                continue
            datos = json.loads(linea.strip())
            estados[wid] = {
                "carga": datos["carga"],
                "posicion_km": datos["posicion_km"],
            }
        except Exception:
            print(f"[GATEWAY] Worker {wid} no disponible")
    return estados


def enviar_pedido(worker_id, pedido):
    """Envía un pedido a un worker. Devuelve True si la respuesta tiene ok:true."""
    ip, puerto = WORKERS[worker_id]
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(TIMEOUT)
        s.connect((ip, puerto))
        archivo = s.makefile("r")
        s.sendall(
            (json.dumps({"tipo": "pedido", "pedido": pedido}) + "\n").encode("utf-8")
        )
        linea = archivo.readline()
        s.close()
        if not linea:
            return False
        datos = json.loads(linea.strip())
        return datos.get("ok") is True
    except Exception:
        return False


def precargar_modelo():
    """Consulta corta a Ollama para cargar el modelo en memoria."""
    try:
        requests.post(
            OLLAMA_URL,
            json={
                "model": MODELO,
                "messages": [{"role": "user", "content": "hola"}],
                "stream": False,
            },
            timeout=10,
        )
        print("[GATEWAY] Modelo precargado")
    except Exception:
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pedidos", type=int, default=10)
    parser.add_argument("--intervalo", type=float, default=1.0)
    parser.add_argument("--modo", choices=["ia", "reglas"], default="ia")
    parser.add_argument("--semilla", type=int, default=None)
    parser.add_argument("--etiqueta", type=str, default="prueba")
    args = parser.parse_args()

    total_pedidos = args.pedidos
    intervalo = args.intervalo
    modo = args.modo
    semilla = args.semilla
    etiqueta = args.etiqueta

    if modo == "ia":
        precargar_modelo()

    manager, queue, pendientes, procesos = iniciar_ipc(
        total=total_pedidos, intervalo=intervalo, semilla=semilla
    )

    registros_dir = os.path.join(BASE_DIR, "registros")
    os.makedirs(registros_dir, exist_ok=True)
    ruta_csv = os.path.join(registros_dir, f"decisiones_{etiqueta}_{modo}.csv")

    asignados = 0
    por_worker = {"7001": 0, "7002": 0}
    por_origen = {"ia": 0, "reglas": 0, "fallback": 0}
    tiempos = []
    esperas = []

    with open(ruta_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["id", "destino_km", "carga_7001", "carga_7002", "worker", "origen", "tiempo_ms", "espera_ms", "motivo"]
        )

        while any(p.is_alive() for p in procesos) or len(pendientes) > 0:
            if len(pendientes) == 0:
                time.sleep(0.1)
                continue

            pedido = pendientes.pop(0)
            pid = pedido["id"]
            destino = pedido["destino_km"]

            estados = consultar_estados()

            if modo == "ia":
                decision = decidir_ia(pedido, estados)
            else:
                decision = decidir_reglas(pedido, estados)

            worker = decision["worker"]
            motivo = decision["motivo"]
            origen = decision["origen"]
            tiempo_ms = decision["tiempo_ms"]

            cargas = {}
            for wid in WORKERS:
                cargas[wid] = estados.get(wid, {}).get("carga", "")

            if worker is None or worker not in WORKERS or not enviar_pedido(worker, pedido):
                if worker is None:
                    detalle = "sin workers disponibles"
                elif worker not in WORKERS:
                    detalle = f"worker {worker} no valido"
                else:
                    detalle = f"envio a worker {worker} fallo"
                print(f"[GATEWAY] Pedido {pid}: {detalle}. Reintentando...")
                pendientes.insert(0, pedido)
                time.sleep(2)
                continue

            espera_ms = int((time.time() - pedido["timestamp"]) * 1000)

            asignados += 1
            por_worker[worker] = por_worker.get(worker, 0) + 1
            por_origen[origen] = por_origen.get(origen, 0) + 1
            tiempos.append(tiempo_ms)
            esperas.append(espera_ms)

            cargas_str = ", ".join(f"{w}={cargas[w]}" for w in WORKERS)
            print(
                f"[GATEWAY] Pedido {pid} (destino {destino} km) | cargas {cargas_str} -> worker {worker} | origen {origen} | {tiempo_ms} ms | espera {espera_ms} ms | {motivo}"
            )

            writer.writerow(
                [pid, destino, cargas["7001"], cargas["7002"], worker, origen, tiempo_ms, espera_ms, motivo]
            )
            f.flush()

    for p in procesos:
        p.join()
    manager.shutdown()

    print("\n=== RESUMEN ===")
    print(f"Total pedidos asignados: {asignados}")
    for wid in WORKERS:
        print(f"  Worker {wid}: {por_worker[wid]}")
    for org in ("ia", "reglas", "fallback"):
        print(f"  Origen {org}: {por_origen[org]}")
    if tiempos:
        print(f"Tiempo promedio de decision: {sum(tiempos) / len(tiempos):.1f} ms")
    else:
        print("Tiempo promedio de decision: 0 ms")
    if esperas:
        print(
            f"Tiempo de espera promedio: {sum(esperas) / len(esperas):.1f} ms | maximo: {max(esperas)} ms"
        )
    else:
        print("Tiempo de espera promedio: 0 ms | maximo: 0 ms")


if __name__ == "__main__":
    main()
