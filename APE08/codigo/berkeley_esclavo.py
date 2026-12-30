#!/usr/bin/env python3
"""Fase 3 - Algoritmo de Berkeley: esclavo (PC2, PC3).

Espera al coordinador por TCP. Cuando recibe PEDIR_HORA responde con su hora
local; cuando recibe AJUSTE suma esos segundos a su reloj y confirma.
Los mensajes viajan en JSON, uno por línea, para leerlos en Wireshark.

Uso:  sudo python3 berkeley_esclavo.py --aplicar
"""
import argparse
import json
import socket
import time
from datetime import datetime

desfase_simulado = 0.0  # solo se usa sin --aplicar (pruebas locales)


def hora(t):
    return datetime.fromtimestamp(t).strftime("%H:%M:%S.%f")[:-3]


def ahora(aplicar):
    return time.time() if aplicar else time.time() + desfase_simulado


def main():
    global desfase_simulado
    p = argparse.ArgumentParser()
    p.add_argument("--puerto", type=int, default=5002)
    p.add_argument("--aplicar", action="store_true", help="cambiar la hora del sistema")
    p.add_argument("--desfase", type=float, default=0.0, help="solo pruebas locales sin --aplicar")
    a = p.parse_args()
    desfase_simulado = a.desfase
    nodo = socket.gethostname() if a.desfase == 0 else f"esclavo{a.puerto}"

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", a.puerto))
    srv.listen(1)
    print(f"[{nodo}] Esclavo esperando al coordinador en TCP {a.puerto}. Hora local: {hora(ahora(a.aplicar))}")

    while True:
        conn, origen = srv.accept()
        with conn, conn.makefile("r") as entrada:
            for linea in entrada:
                msg = json.loads(linea)
                if msg["tipo"] == "PEDIR_HORA":
                    t = ahora(a.aplicar)
                    conn.sendall((json.dumps({"tipo": "HORA", "nodo": nodo, "t_local": t}) + "\n").encode())
                    print(f"[{nodo}] Coordinador pide la hora -> respondo {hora(t)}")
                elif msg["tipo"] == "AJUSTE":
                    ajuste = msg["segundos"]
                    if a.aplicar:
                        time.clock_settime(time.CLOCK_REALTIME, time.time() + ajuste)
                    else:
                        desfase_simulado += ajuste
                    t = ahora(a.aplicar)
                    conn.sendall((json.dumps({"tipo": "OK", "nodo": nodo, "t_local": t}) + "\n").encode())
                    print(f"[{nodo}] Orden de ajuste: {ajuste:+.3f} s -> nueva hora {hora(t)}")


if __name__ == "__main__":
    main()
