# APE 04: Asignación de pedidos con IPC, sockets TCP y un agente de IA

Práctica 4 de Sistemas Distribuidos. Un servidor central genera pedidos de delivery, consulta la carga de dos repartidores (workers) y le pide a un modelo de IA local, ejecutado con Ollama, que decida a cuál enviar cada pedido. Los pedidos viajan entre procesos por una cola IPC y entre equipos por sockets TCP.

- **Reporte:** [APE04.pdf](APE04.pdf)
- **Estudiante:** Ariana Alejandra Córdova Betancourt
- **Código base:** [repositorio del docente](https://github.com/joseguaman1/distribuidos), carpeta `practica4`

## Cómo funciona

1. En el servidor central, el **productor** genera pedidos con un destino entre el km 0 y el km 20 y los pone en una `multiprocessing.Queue`. El **procesador**, en otro proceso, los saca de la cola, los valida y los deja en una lista de memoria compartida.
2. El **gateway** toma cada pedido de esa lista y pregunta a cada worker, por TCP, cuántos pedidos tiene pendientes y en qué kilómetro está.
3. El **agente de IA** (`agente_ia.py`) recibe el pedido, la carga y la distancia de cada worker, y le pide al modelo `qwen2.5:7b` que elija. Si el modelo falla o responde algo inválido, se usa una regla fija: `costo = carga × 2 + distancia`.
4. El gateway envía el pedido por TCP al worker elegido. El worker lo pone en su cola y simula la entrega con una espera proporcional a la distancia.

Cada decisión se guarda en un CSV dentro de `registros/`, y `analisis.py` compara después los resultados de la IA con los de la regla fija.

```
Servidor central (main.py)                      Red Docker delivery_net
┌──────────────────────────────────┐          ┌───────────────────────────┐
│ productor → Queue → procesador   │   TCP    │ worker 7001  172.30.0.11  │
│        ↓ memoria compartida      │ ───────► │ posición: km 3            │
│ gateway ↔ agente_ia ↔ Ollama     │          ├───────────────────────────┤
│                                  │ ───────► │ worker 7002  172.30.0.12  │
└──────────────────────────────────┘          │ posición: km 15           │
                                              └───────────────────────────┘
```

La guía pide ejecutar los workers en otras computadoras. Como no se contaba con una segunda computadora, cada worker corre en su propio contenedor Docker, con IP propia y sin memoria compartida con el servidor central. Para usar computadoras reales basta con cambiar las IP de `WORKERS` en `main.py`.

## Estructura

```
codigo/
├── main.py                      ← servidor central: IPC + gateway
├── analisis.py                  ← comparación IA vs. regla fija
├── requirements.txt
├── cliente_system/ipc_system/
│   ├── main.py                  ← crea la cola, la memoria compartida y los procesos
│   └── controls/
│       ├── productor.py
│       └── procesador.py
├── gateway-system/
│   └── agente_ia.py             ← consulta a Ollama y regla fija de respaldo
├── servidores-system/
│   ├── worker.py
│   ├── Dockerfile
│   └── docker-compose.yml
└── registros/                   ← CSV de cada escenario y gráfico comparativo
```

## Requisitos

- Python 3.10 o superior (se probó con 3.14)
- Docker y Docker Compose
- Ollama con el modelo `qwen2.5:7b` (unos 4.7 GB)
- Librerías de Python: `requests` y `matplotlib`

## Ejecución

1. Clonar el repositorio e instalar las dependencias:

   ```
   git clone https://github.com/ArisCorBet/SistemasDistribuido-APEs.git
   cd SistemasDistribuido-APEs/APE04/codigo
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Descargar el modelo:

   ```
   ollama pull qwen2.5:7b
   ```

3. Levantar los workers y seguir sus registros:

   ```
   cd servidores-system
   docker compose up -d --build
   docker compose logs -f
   ```

4. En otra terminal, desde `APE04/codigo`, ejecutar el servidor central:

   ```
   python main.py --pedidos 6 --intervalo 1 --modo ia
   ```

Opciones de `main.py`:

| Opción | Qué hace | Por defecto |
|---|---|---|
| `--pedidos` | Cantidad de pedidos a generar | 10 |
| `--intervalo` | Segundos entre un pedido y otro | 1.0 |
| `--modo` | `ia` o `reglas` | `ia` |
| `--semilla` | Genera siempre los mismos destinos, para comparar los dos modos | ninguna |
| `--etiqueta` | Nombre del CSV en `registros/` | `prueba` |

Para probar el agente de IA sin el resto del sistema: `python gateway-system/agente_ia.py`.

## Escenarios de prueba

Antes de cada ejecución se reiniciaron los contenedores, para que los workers empezaran sin pedidos:

```
cd servidores-system
docker compose up -d --force-recreate
```

| Escenario | Workers | Comando |
|---|---|---|
| 1. Pedidos simultáneos | `docker compose up -d --force-recreate` | `python main.py --pedidos 15 --intervalo 0.2 --modo ia --semilla 42 --etiqueta simultaneos` |
| 2. Carga alta | `SEG_POR_KM=2 docker compose up -d --force-recreate` | `python main.py --pedidos 10 --intervalo 0.5 --modo ia --semilla 7 --etiqueta carga_alta` |
| 3. Caída de un worker | `SEG_POR_KM=2 docker compose up -d --force-recreate` | `python main.py --pedidos 12 --intervalo 0.5 --modo ia --semilla 3 --etiqueta worker_caido` y, durante la ejecución, `docker kill worker2` |

Los escenarios 1 y 2 se repitieron con `--modo reglas`. Luego se generó la comparación:

```
python analisis.py
```

## Resultados

| | IA, escenario 1 | Regla, escenario 1 | IA, escenario 2 | Regla, escenario 2 |
|---|---|---|---|---|
| Decisión promedio | 1630.2 ms | < 1 ms | 1485.8 ms | < 1 ms |
| Espera promedio de un pedido | 11 894.4 ms | 33.7 ms | 6039.6 ms | 32.5 ms |
| Pedidos al 7001 / 7002 | 9 / 6 | 8 / 7 | 7 / 3 | 6 / 4 |

- El modelo tardó alrededor de 1.5 s por decisión. Como el gateway asigna los pedidos de uno en uno, con la IA los pedidos se acumularon en el servidor central.
- La IA tendió a elegir el worker más cercano aunque tuviera más pedidos en cola, y en 14 de 37 decisiones su justificación no coincidía con los datos.
- En el escenario 3, el worker 7002 se apagó con 4 pedidos pendientes y esos pedidos se perdieron, porque su cola solo existe en memoria y el gateway no recibe confirmación de entrega.

Con solo dos variables, carga y distancia, la regla fija fue más rápida y repartió mejor los pedidos. El análisis completo está en el reporte.

## Uso de IA

El uso de herramientas de IA generativa en el código y en el reporte se detalla en la sección 10 del [reporte](APE04.pdf).
