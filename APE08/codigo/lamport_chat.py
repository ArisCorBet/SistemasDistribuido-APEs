#!/usr/bin/env python3
"""Fase 4 - Relojes lógicos de Lamport: chat distribuido (PC1, PC2, PC3).

Cada nodo tiene un contador lógico que empieza en 0.
- Al enviar: L = L + 1 y el mensaje viaja con (L, texto).
- Al recibir: L = max(L, L_recibido) + 1.
Cada nodo envía 3 mensajes, alternando el destino, con pausas al azar para
que los mensajes se crucen. Los mensajes viajan por UDP en JSON.

Uso:  python3 lamport_chat.py
"""
import argparse
import json
import random
import socket
import threading
import time
from datetime import datetime

NODOS = {"pc1": "192.168.56.10:5003", "pc2": "192.168.56.11:5003", "pc3": "192.168.56.12:5003"}

L = 0
candado = threading.Lock()


def hora():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def direccion(texto):
    ip, puerto = texto.split(":")
    return ip, int(puerto)


def recibir(sock, yo, fin):
    global L
    sock.settimeout(0.5)
    while time.time() < fin:
        try:
            datos, _ = sock.recvfrom(1024)
        except socket.timeout:
            continue
        msg = json.loads(datos.decode())
        with candado:
            antes = L
            L = max(L, msg["L"]) + 1
            print(f"{hora()} [{yo}] RECIBE de {msg['de']} (L={msg['L']}) \"{msg['texto']}\" "
                  f"-> max({antes}, {msg['L']}) + 1 = {L}", flush=True)


def main():
    global L
    p = argparse.ArgumentParser()
    p.add_argument("--yo", default=socket.gethostname())
    p.add_argument("--nodos", help="pruebas locales: pc1=127.0.0.1:6001,pc2=...")
    p.add_argument("--duracion", type=float, default=10)
    a = p.parse_args()
    nodos = dict(x.split("=") for x in a.nodos.split(",")) if a.nodos else NODOS
    yo = a.yo
    otros = [n for n in nodos if n != yo]

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", direccion(nodos[yo])[1]))
    fin = time.time() + a.duracion
    hilo = threading.Thread(target=recibir, args=(sock, yo, fin))
    hilo.start()
    print(f"{hora()} [{yo}] Inicio del chat. L = {L}", flush=True)

    random.seed(yo)
    time.sleep(1)  # esperar a que todos los nodos estén escuchando
    for i in range(3):
        time.sleep(random.uniform(0.3, 2.0))
        destino = otros[i % len(otros)]
        texto = f"Mensaje {i + 1} de {yo}"
        with candado:
            L += 1
            msg = {"de": yo, "para": destino, "L": L, "texto": texto}
            sock.sendto(json.dumps(msg).encode(), direccion(nodos[destino]))
            print(f"{hora()} [{yo}] ENVIA a {destino} (L={L}) \"{texto}\"", flush=True)

    hilo.join()
    print(f"{hora()} [{yo}] Fin del chat. L final = {L}", flush=True)


if __name__ == "__main__":
    main()
