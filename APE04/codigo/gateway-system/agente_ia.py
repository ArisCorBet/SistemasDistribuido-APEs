import json
import time

import requests

# ==============================================================================
# CONFIGURACIÓN OLLAMA (local)
# ==============================================================================
OLLAMA_URL = "http://localhost:11434/api/chat"
MODELO = "qwen2.5:7b"


def decidir_ia(pedido: dict, workers: dict) -> dict:
    """
    Asigna un pedido a un worker consultando al modelo de Ollama.

    pedido: {"id": int, "destino_km": float}
    workers: {"7001": {"carga": int, "posicion_km": float}, ...} (solo disponibles)

    Devuelve: {"worker": str|None, "motivo": str, "origen": "ia"|"reglas", "tiempo_ms": int}
    """
    start = time.time()

    if not workers:
        return {
            "worker": None,
            "motivo": "sin workers disponibles",
            "origen": "reglas",
            "tiempo_ms": 0,
        }

    # 1. Calcular distancias ya resueltas (el modelo no debe hacer cuentas)
    destino_km = pedido["destino_km"]
    workers_info = {}
    for wid, info in workers.items():
        distancia = round(abs(destino_km - info["posicion_km"]), 1)
        workers_info[wid] = {
            "carga": info["carga"],
            "distancia_km": distancia,
        }

    worker_keys = list(workers_info.keys())
    enum_validos = ", ".join(f'"{k}"' for k in worker_keys)

    # 2. Tabla de workers para el prompt
    tabla_lineas = [
        f"{wid} | {info['carga']} | {info['distancia_km']}"
        for wid, info in workers_info.items()
    ]
    tabla_workers = "\n".join(tabla_lineas)

    # 3. Prompt para el modelo
    prompt = f"""
Eres el asignador de pedidos de un servicio de delivery.
Debes elegir el worker (repartidor) que entregaría el pedido ANTES.

Pedido:
- ID: {pedido['id']}
- Destino: {destino_km} km

Workers disponibles:
Worker | Pedidos en cola | Distancia al destino (km)
{tabla_workers}

Importante: cada pedido en la cola de un repartidor es una entrega completa que
debe terminar ANTES de empezar este nuevo pedido. Por lo tanto, un repartidor
muy cercano pero con muchos pedidos en cola puede tardar más que uno lejano
que no tiene pedidos pendientes.

Instrucciones para la respuesta:
- En "analisis" escribe, para cada worker, cuántos pedidos tiene en cola y a
  cuántos km está del destino, copiando exactamente los números de la tabla.
  Luego compara los workers antes de decidir.
- En "motivo" justifica tu elección en una frase usando los números reales
  de la tabla.
- No uses fórmulas ni pesos numéricos para combinar carga y distancia.

Responde ÚNICAMENTE con un objeto JSON estricto, sin bloques de markdown, con esta estructura:
{{"analisis": "...", "worker": "7001", "motivo": "explicación breve"}}

El campo "worker" debe ser uno de: {enum_validos}.
Los campos "analisis", "worker" y "motivo" son obligatorios.
"""

    payload = {
        "model": MODELO,
        "messages": [
            {"role": "system", "content": "Responde siempre exclusivamente en formato JSON sin bloques de markdown."},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {"temperature": 0},
        "format": {
            "type": "object",
            "properties": {
                "analisis": {"type": "string"},
                "worker": {"type": "string", "enum": worker_keys},
                "motivo": {"type": "string"},
            },
            "required": ["analisis", "worker", "motivo"],
            "additionalProperties": False,
        },
    }

    try:
        respuesta = requests.post(OLLAMA_URL, json=payload, timeout=30)
        respuesta.raise_for_status()
        res_json = respuesta.json()
        contenido = res_json["message"]["content"]

        try:
            decision = json.loads(contenido)
        except (json.JSONDecodeError, TypeError) as e:
            causa = "JSON invalido"
            reglas = decidir_reglas(pedido, workers)
            return {
                "worker": reglas["worker"],
                "motivo": f"Fallback ({causa}): {reglas['motivo']}",
                "analisis": "",
                "origen": "fallback",
                "tiempo_ms": int((time.time() - start) * 1000),
            }

        worker = decision.get("worker")
        motivo = decision.get("motivo", "")
        analisis = decision.get("analisis", "")

        if worker not in workers:
            causa = "worker invalido"
            reglas = decidir_reglas(pedido, workers)
            return {
                "worker": reglas["worker"],
                "motivo": f"Fallback ({causa}): {reglas['motivo']}",
                "analisis": "",
                "origen": "fallback",
                "tiempo_ms": int((time.time() - start) * 1000),
            }

        return {
            "worker": worker,
            "motivo": motivo,
            "analisis": analisis,
            "origen": "ia",
            "tiempo_ms": int((time.time() - start) * 1000),
        }

    except Exception as e:
        print(f"[ERROR AGENTE IA]: {e}")
        causa = f"excepcion: {e}"
        reglas = decidir_reglas(pedido, workers)
        return {
            "worker": reglas["worker"],
            "motivo": f"Fallback ({causa}): {reglas['motivo']}",
            "analisis": "",
            "origen": "fallback",
            "tiempo_ms": int((time.time() - start) * 1000),
        }


def decidir_reglas(pedido: dict, workers: dict) -> dict:
    """
    Asigna un pedido a un worker usando una regla determinista.

    Costo = carga * 2 + distancia_km. Se elige el menor costo.
    Empate: se elige el de menor carga.

    Devuelve: {"worker": str|None, "motivo": str, "origen": "reglas", "tiempo_ms": int}
    """
    start = time.time()

    if not workers:
        return {
            "worker": None,
            "motivo": "sin workers disponibles",
            "origen": "reglas",
            "tiempo_ms": 0,
        }

    destino_km = pedido["destino_km"]
    mejor_worker = None
    mejor_costo = None

    for wid, info in workers.items():
        distancia = round(abs(destino_km - info["posicion_km"]), 1)
        costo = info["carga"] * 2 + distancia

        carga_mejor = workers[mejor_worker]["carga"] if mejor_worker is not None else float("inf")

        if (
            mejor_costo is None
            or costo < mejor_costo
            or (costo == mejor_costo and info["carga"] < carga_mejor)
        ):
            mejor_costo = costo
            mejor_worker = wid

    return {
        "worker": mejor_worker,
        "motivo": f"Regla: costo = carga*2 + distancia = {mejor_costo}",
        "origen": "reglas",
        "tiempo_ms": int((time.time() - start) * 1000),
    }


if __name__ == "__main__":
    print("=" * 60)
    print("PRUEBAS - Asignación de pedidos delivery (IA vs Reglas)")
    print("=" * 60)

    casos = [
        {
            "nombre": "Caso 1: Worker cercano muy cargado vs lejano libre",
            "pedido": {"id": 101, "destino_km": 10.0},
            "workers": {
                "7001": {"carga": 8, "posicion_km": 9.0},   # a 1 km, muy cargado
                "7002": {"carga": 0, "posicion_km": 18.0},  # a 8 km, libre
            },
        },
        {
            "nombre": "Caso 2: Solo un worker disponible",
            "pedido": {"id": 102, "destino_km": 5.0},
            "workers": {
                "7001": {"carga": 3, "posicion_km": 4.0},
            },
        },
        {
            "nombre": "Caso 3: Misma carga, distinta distancia",
            "pedido": {"id": 103, "destino_km": 20.0},
            "workers": {
                "7001": {"carga": 2, "posicion_km": 18.0},
                "7002": {"carga": 2, "posicion_km": 25.0},
            },
        },
        {
            "nombre": "Caso 4: Caso ajustado",
            "pedido": {"id": 104, "destino_km": 5.0},
            "workers": {
                "7001": {"carga": 3, "posicion_km": 4.0},  # a 1 km
                "7002": {"carga": 0, "posicion_km": 11.0}, # a 6 km
            },
        },
    ]

    for caso in casos:
        print(f"\n{caso['nombre']}")
        print("-" * 60)
        print(f"Pedido: {caso['pedido']}")

        destino = caso["pedido"]["destino_km"]
        distancias = {
            wid: round(abs(destino - info["posicion_km"]), 1)
            for wid, info in caso["workers"].items()
        }
        print(f"Workers: {caso['workers']}")
        print(f"Distancias al destino (km): {distancias}")

        decision_ia = decidir_ia(caso["pedido"], caso["workers"])
        decision_reglas = decidir_reglas(caso["pedido"], caso["workers"])

        print("\n[IA] Decisión:")
        print(f"  worker   : {decision_ia['worker']}")
        print(f"  analisis : {decision_ia['analisis']}")
        print(f"  motivo   : {decision_ia['motivo']}")
        print(f"  origen   : {decision_ia['origen']}")
        print(f"  tiempo_ms: {decision_ia['tiempo_ms']}")

        print("\n[REGLAS] Decisión:")
        print(f"  worker   : {decision_reglas['worker']}")
        print(f"  motivo   : {decision_reglas['motivo']}")
        print(f"  origen   : {decision_reglas['origen']}")
        print(f"  tiempo_ms: {decision_reglas['tiempo_ms']}")

        print("\n" + "=" * 60)
