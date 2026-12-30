#!/usr/bin/env python3
"""Fase 2 - Algoritmo de Cristian: servidor de tiempo (PC1).

Espera solicitudes por UDP y responde de inmediato con su hora actual (t2).
Los mensajes viajan en JSON de texto plano para poder leerlos en Wireshark.

Uso:  python3 cristian_servidor.py [--puerto 5001]
"""
import argparse
import json
import socket
import time
from datetime import datetime


def hora(t):
    return datetime.fromtimestamp(t).strftime("%H:%M:%S.%f")[:-3]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--puerto", type=int, default=5001)
    a = p.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", a.puerto))
    print(f"[SERVIDOR] Servidor de tiempo escuchando en UDP {a.puerto}. Hora local: {hora(time.time())}")

    while True:
        datos, origen = sock.recvfrom(1024)
        t2 = time.time()  # hora del servidor, tomada apenas llega la solicitud
        try:
            msg = json.loads(datos.decode())
        except ValueError:
            continue
        resp = {"tipo": "RESPUESTA", "seq": msg.get("seq"), "t2": t2}
        sock.sendto(json.dumps(resp).encode(), origen)
        print(f"[SERVIDOR] {msg.get('nodo', origen[0])} seq={msg.get('seq')} -> t2 = {hora(t2)}")


if __name__ == "__main__":
    main()
