# APE 09: Implementación de algoritmos de exclusión mutua

Práctica 9 de Sistemas Distribuidos. Se ejecutan y analizan tres algoritmos de exclusión mutua distribuida: Servidor Centralizado, Ricart-Agrawala y Anillo de Token. Cada nodo es un proceso de Python y los canales de comunicación se simulan con colas (`multiprocessing.Queue`).

- **Reporte:** [APE09.pdf](APE09.pdf)
- **Estudiante:** Ariana Alejandra Córdova Betancourt
- **Código:** [codigo/](codigo)

## Archivos

| Archivo | Qué hace |
|---|---|
| `codigo/algoritmos_exclusion.py` | Script de la guía con un menú para ejecutar los tres algoritmos |
| `codigo/inanicion.py` | Versión modificada para el experimento de inanición en el Anillo de Token |

## Requisitos

- Linux (o WSL)
- Python 3.8 o superior
- Solo librerías estándar: `multiprocessing`, `queue`, `time`, `random`

## Ejecución

```
cd codigo
python3 algoritmos_exclusion.py
```

El menú pide elegir el algoritmo:

```
1. Servidor Centralizado
2. Ricart y Agrawala
3. Anillo de Token
```

Para el experimento de inanición se ejecuta `python3 inanicion.py` y se elige la opción 3.

## Qué se observó

| Algoritmo | Mensajes para entrar a la SC | Inanición | Punto único de falla |
|---|---|---|---|
| Servidor Centralizado | 2 (REQUEST y GRANT), 3 con el RELEASE | No, la cola es FIFO | Sí, el servidor |
| Ricart-Agrawala | 2(N−1) = 4 con 3 nodos | No; en los empates gana el ID menor | No hay uno central, pero si cae un nodo los demás se bloquean |
| Anillo de Token | De 0 a N−1 = 2 | No, el token pasa por todos en orden | Sí, si se pierde el token o cae un nodo |

En el experimento de inanición, el Nodo 0 se modificó para que siempre quiera entrar a la sección crítica y no espere fuera de ella. Aun así, los Nodos 1 y 2 siguieron entrando, porque el token tiene que dar toda la vuelta al anillo antes de volver al Nodo 0.

## Uso de IA

El uso de herramientas de IA se detalla al final del [reporte](APE09.pdf).
