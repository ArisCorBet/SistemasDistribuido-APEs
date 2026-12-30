#!/usr/bin/env python3
"""Fase 3 - Algoritmo de Berkeley: coordinador (PC1).

1. Pide la hora a cada esclavo y mide el RTT de cada respuesta.
2. Estima la hora del esclavo en el momento de recibirla: t_esclavo + RTT/2.
   Así el retraso de la red no se confunde con un atraso del reloj.
3. Calcula la diferencia de cada reloj con el suyo y el promedio de las
   tres diferencias (incluida la del coordinador, que es 0).
4. Envía a cada esclavo cuántos segundos debe sumar y ajusta su propio reloj.
5. Vuelve a pedir la hora para verificar que todos quedaron iguales.

Uso:  sudo python3 berkeley_coordinador.py --esclavos 192.168.56.11 192.168.56.12 --aplicar
"""
import argparse
import json
import socket
import time
from datetime import datetime

desfase_simulado = 0.0


def hora(t):
    return datetime.fromtimestamp(t).strftime("%H:%M:%S.%f")[:-3]


def ahora(aplicar):
    return time.time() if aplicar else time.time() + desfase_simulado


def enviar(conn, entrada, msg):
    conn.sendall((json.dumps(msg) + "\n").encode())
    return json.loads(entrada.readline())


def consultar(conexiones, aplicar):
    """Devuelve {nodo: (diferencia, rtt)} respecto al reloj del coordinador."""
    resultado = {}
    for ip, (conn, entrada) in conexiones.items():
        t0 = ahora(aplicar)
        resp = enviar(conn, entrada, {"tipo": "PEDIR_HORA"})
        t1 = ahora(aplicar)
        rtt = t1 - t0
        estimada = resp["t_local"] + rtt / 2
        resultado[ip] = (resp["nodo"], estimada - t1, rtt)
    return resultado


def main():
    global desfase_simulado
    p = argparse.ArgumentParser()
    p.add_argument("--esclavos", nargs="+", default=["192.168.56.11", "192.168.56.12"])
    p.add_argument("--puerto", type=int, default=5002)
    p.add_argument("--aplicar", action="store_true", help="cambiar la hora del sistema")
    p.add_argument("--desfase", type=float, default=0.0, help="solo pruebas locales sin --aplicar")
    a = p.parse_args()
    desfase_simulado = a.desfase
    yo = socket.gethostname()

    conexiones = {}
    for destino in a.esclavos:
        ip, _, puerto = destino.partition(":")
        conn = socket.create_connection((ip, int(puerto or a.puerto)))
        conexiones[destino] = (conn, conn.makefile("r"))

    print(f"[{yo}] Coordinador. Hora local: {hora(ahora(a.aplicar))}")
    datos = consultar(conexiones, a.aplicar)
    for nodo, dif, rtt in datos.values():
        print(f"[{yo}] {nodo}: diferencia {dif:+.3f} s (RTT {rtt*1000:.3f} ms)")

    diferencias = [0.0] + [dif for _, dif, _ in datos.values()]
    promedio = sum(diferencias) / len(diferencias)
    print(f"[{yo}] Promedio de las {len(diferencias)} diferencias: {promedio:+.3f} s")

    for destino, (conn, entrada) in conexiones.items():
        nodo, dif, _ = datos[destino]
        ajuste = promedio - dif
        print(f"[{yo}] Ordena a {nodo}: ajusta tu reloj {ajuste:+.3f} s")
        enviar(conn, entrada, {"tipo": "AJUSTE", "segundos": ajuste})

    print(f"[{yo}] Ajuste propio: {promedio:+.3f} s")
    if a.aplicar:
        time.clock_settime(time.CLOCK_REALTIME, time.time() + promedio)
    else:
        desfase_simulado += promedio
    print(f"[{yo}] Nueva hora local: {hora(ahora(a.aplicar))}")

    time.sleep(0.5)
    print(f"[{yo}] Verificación:")
    for nodo, dif, rtt in consultar(conexiones, a.aplicar).values():
        print(f"[{yo}]   {nodo}: diferencia {dif*1000:+.3f} ms (RTT {rtt*1000:.3f} ms)")

    for conn, entrada in conexiones.values():
        entrada.close()
        conn.close()


if __name__ == "__main__":
    main()
