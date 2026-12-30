#!/usr/bin/env python3
"""Fase 5 - Vectores de tiempo (PC1, PC2, PC3).

Cada nodo guarda un vector [pc1, pc2, pc3] que empieza en [0, 0, 0].
- Evento local: incremento mi posición.
- Envío: incremento mi posición y envío una copia del vector con el mensaje.
- Recepción: W[i] = max(W[i], V[i]) para cada i y luego incremento mi posición.

Prueba de la guía:
  1. PC2 envía a PC3 (con retardo de red agregado con tc netem en PC2).
  2. Mientras ese mensaje viaja, PC1 envía a PC3.
  3. PC3 recibe los dos y compara sus vectores: son concurrentes.
  4. Después PC3 responde a PC1, para mostrar también una relación causal.

Uso (en los tres nodos a la vez):  python3 vector_reloj.py --inicio <epoch>
"""
import argparse
import json
import socket
import time
from datetime import datetime

NODOS = {"pc1": "192.168.56.10:5004", "pc2": "192.168.56.11:5004", "pc3": "192.168.56.12:5004"}
ORDEN = ["pc1", "pc2", "pc3"]


def hora():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def direccion(texto):
    ip, puerto = texto.split(":")
    return ip, int(puerto)


def comparar(a, b, na, nb):
    """Relación entre dos vectores: causal (→) o concurrente (||)."""
    if all(x <= y for x, y in zip(a, b)) and a != b:
        return f"{na} {a} → {nb} {b}: {na} pasó antes que {nb} (relación causal)"
    if all(x >= y for x, y in zip(a, b)) and a != b:
        return f"{nb} {b} → {na} {a}: {nb} pasó antes que {na} (relación causal)"
    return f"{na} {a} || {nb} {b}: ningún vector es mayor, los eventos son CONCURRENTES"


class Nodo:
    def __init__(self, yo, nodos):
        self.yo = yo
        self.i = ORDEN.index(yo)
        self.nodos = nodos
        self.W = [0, 0, 0]
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("0.0.0.0", direccion(nodos[yo])[1]))
        self.sock.settimeout(8)

    def log(self, texto):
        print(f"{hora()} [{self.yo}] {texto}", flush=True)

    def evento_local(self):
        self.W[self.i] += 1
        self.log(f"EVENTO LOCAL -> W = {self.W}")

    def enviar(self, destino, texto):
        self.W[self.i] += 1
        msg = {"de": self.yo, "para": destino, "V": list(self.W), "texto": texto}
        self.sock.sendto(json.dumps(msg).encode(), direccion(self.nodos[destino]))
        self.log(f"ENVIA a {destino} \"{texto}\" con V = {self.W}")
        return list(self.W)

    def recibir(self):
        datos, _ = self.sock.recvfrom(1024)
        msg = json.loads(datos.decode())
        antes = list(self.W)
        self.W = [max(w, v) for w, v in zip(self.W, msg["V"])]
        self.W[self.i] += 1
        self.log(f"RECIBE de {msg['de']} \"{msg['texto']}\" V = {msg['V']} | "
                 f"max({antes}, {msg['V']}) y +1 en mi posición -> W = {self.W}")
        return msg


def esperar(inicio, segundos):
    time.sleep(max(0, inicio + segundos - time.time()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--yo", default=socket.gethostname())
    p.add_argument("--inicio", type=float, required=True, help="hora de inicio común (epoch)")
    p.add_argument("--nodos", help="pruebas locales: pc1=127.0.0.1:6001,pc2=...")
    a = p.parse_args()
    nodos = dict(x.split("=") for x in a.nodos.split(",")) if a.nodos else NODOS
    n = Nodo(a.yo, nodos)
    n.log(f"Inicio. W = {n.W}")

    esperar(a.inicio, 0.2)
    n.evento_local()

    if n.yo == "pc2":
        esperar(a.inicio, 0.5)
        n.enviar("pc3", "Mensaje de pc2")

    elif n.yo == "pc1":
        esperar(a.inicio, 0.7)  # el mensaje de pc2 todavía va en camino
        v_pc1 = n.enviar("pc3", "Mensaje de pc1")
        msg = n.recibir()
        n.log("Comparación: " + comparar(v_pc1, msg["V"], "envío de pc1", "respuesta de pc3"))

    elif n.yo == "pc3":
        m1 = n.recibir()
        m2 = n.recibir()
        n.log("Comparación: " + comparar(m1["V"], m2["V"], f"envío de {m1['de']}", f"envío de {m2['de']}"))
        time.sleep(0.3)
        n.enviar("pc1", "Respuesta de pc3")

    n.log(f"Fin. W final = {n.W}")


if __name__ == "__main__":
    main()
