import multiprocessing
import sys
import os

#sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import ipc_system.controls.productor as productor
import ipc_system.controls.procesador as procesador


def iniciar_ipc(total=None, intervalo=1.0, semilla=None):
    manager = multiprocessing.Manager()
    queue = multiprocessing.Queue()
    pendientes = manager.list()

    p1 = multiprocessing.Process(
        target=productor.productor_main, args=(queue, total, intervalo, semilla)
    )
    p2 = multiprocessing.Process(target=procesador.procesador_main, args=(queue, pendientes))

    p1.start()
    p2.start()

    return manager, queue, pendientes, [p1, p2]


if __name__ == "__main__":
    manager, queue, pendientes, procesos = iniciar_ipc(total=5, intervalo=0.5)

    for p in procesos:
        p.join()

    print("[IPC] Pedidos en memoria compartida:")
    print(list(pendientes))
