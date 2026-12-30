#!/usr/bin/env python3
"""Fase 2 - Algoritmo de Cristian: cliente (PC2, PC3).

1. Guarda su hora local antes de enviar la solicitud (t1).
2. Envía la solicitud al servidor y recibe su hora (t2).
3. Guarda su hora local al recibir la respuesta (t3).
4. Calcula RTT = t3 - t1, Delay = RTT / 2 y Nuevo_Tiempo = t2 + Delay.
5. Con --aplicar cambia la hora del sistema (necesita sudo) y hace una
   solicitud de verificación para medir la diferencia que queda con el servidor.

Uso:  sudo python3 cristian_cliente.py --servidor 192.168.56.10 --aplicar
"""
import argparse
import json
import socket
import time
from datetime import datetime


def hora(t):
    return datetime.fromtimestamp(t).strftime("%H:%M:%S.%f")[:-3]


def consultar(sock, servidor, puerto, nodo, seq):
    t1 = time.time()
    sock.sendto(json.dumps({"tipo": "SOLICITUD", "nodo": nodo, "seq": seq}).encode(), (servidor, puerto))
    datos, _ = sock.recvfrom(1024)
    t3 = time.time()
    t2 = json.loads(datos.decode())["t2"]
    rtt = t3 - t1
    delay = rtt / 2
    nuevo = t2 + delay
    return t1, t2, t3, rtt, delay, nuevo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--servidor", default="192.168.56.10")
    p.add_argument("--puerto", type=int, default=5001)
    p.add_argument("--rondas", type=int, default=5)
    p.add_argument("--aplicar", action="store_true", help="cambiar la hora del sistema")
    a = p.parse_args()

    nodo = socket.gethostname()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2)

    print(f"[{nodo}] Hora local antes de sincronizar: {hora(time.time())}")
    mejor = None
    for seq in range(1, a.rondas + 1):
        t1, t2, t3, rtt, delay, nuevo = consultar(sock, a.servidor, a.puerto, nodo, seq)
        desfase = nuevo - t3  # cuánto hay que sumar al reloj local
        print(f"[{nodo}] seq={seq} t1={hora(t1)} t2={hora(t2)} t3={hora(t3)} "
              f"RTT={rtt*1000:.3f} ms Delay={delay*1000:.3f} ms desfase={desfase:+.3f} s")
        if mejor is None or rtt < mejor[0]:
            mejor = (rtt, desfase)  # Cristian usa la respuesta con menor RTT
        time.sleep(0.2)

    rtt, desfase = mejor
    print(f"[{nodo}] Se usa la respuesta con menor RTT ({rtt*1000:.3f} ms): ajuste de {desfase:+.3f} s")

    if a.aplicar:
        time.clock_settime(time.CLOCK_REALTIME, time.time() + desfase)
        print(f"[{nodo}] Hora local ajustada: {hora(time.time())}")
        _, t2, t3, rtt, _, nuevo = consultar(sock, a.servidor, a.puerto, nodo, 0)
        print(f"[{nodo}] Verificación: diferencia con el servidor = {(t3 - nuevo)*1000:+.3f} ms "
              f"(RTT {rtt*1000:.3f} ms)")


if __name__ == "__main__":
    main()
