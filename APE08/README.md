# APE 08: Sincronización de relojes en sistemas distribuidos

Práctica 8 de Sistemas Distribuidos. Se implementan en Python los algoritmos de Cristian y Berkeley (relojes físicos) y de Lamport y vectores de tiempo (relojes lógicos), y se analiza en Wireshark cómo viajan los tiempos dentro de los paquetes y cómo afecta la latencia de red a cada algoritmo.

- **Reporte:** [APE08.pdf](APE08.pdf)
- **Estudiante:** Ariana Alejandra Córdova Betancourt
- **Código:** [codigo/](codigo)
- **Capturas de red:** [capturas/](capturas)

## Entorno

La guía pide cinco computadoras conectadas a un switch. En su lugar se usaron tres máquinas virtuales de Debian 13 en VirtualBox, sin entorno gráfico, conectadas en una red solo anfitrión (`vboxnet0`).

| Nodo | IP | Rol |
|---|---|---|
| PC1 | 192.168.56.10 | Servidor de tiempo (Cristian) y coordinador (Berkeley) |
| PC2 | 192.168.56.11 | Cliente y esclavo |
| PC3 | 192.168.56.12 | Cliente y esclavo |

En las tres máquinas se desactivó la sincronización automática de la hora (NTP y VirtualBox) para poder desfasar sus relojes. El tráfico se capturó con `tcpdump` en PC1, con las tarjetas en modo promiscuo, y se analizó en Wireshark. La latencia y el jitter se simularon con `tc netem`.

## Código

| Archivo | Fase | Protocolo y puerto | Dónde corre |
|---|---|---|---|
| `cristian_servidor.py` | 2. Cristian | UDP 5001 | PC1 |
| `cristian_cliente.py` | 2. Cristian | UDP 5001 | PC2 y PC3 |
| `berkeley_coordinador.py` | 3. Berkeley | TCP 5002 | PC1 |
| `berkeley_esclavo.py` | 3. Berkeley | TCP 5002 | PC2 y PC3 |
| `lamport_chat.py` | 4. Lamport | UDP 5003 | Los tres nodos |
| `vector_reloj.py` | 5. Vectores de tiempo | UDP 5004 | Los tres nodos |
| `demo.sh` | Todas | | La laptop anfitriona |

Los programas solo usan la librería estándar de Python 3, y los mensajes viajan en JSON para que se puedan leer en Wireshark.

## Ejecución

Con las tres máquinas virtuales encendidas y los `.py` copiados a cada una, desde la laptop:

```
./demo.sh red        # ping entre los tres nodos
./demo.sh cristian   # desfasa PC2 y PC3 y los sincroniza con PC1
./demo.sh berkeley   # desfasa los tres relojes y los lleva al promedio
./demo.sh lamport    # chat con relojes lógicos
./demo.sh vector     # prueba de concurrencia con vectores de tiempo
./demo.sh limpiar    # quita los retardos y sincroniza las horas
```

## Capturas de red

| Archivo | Contenido |
|---|---|
| `cristian_pc1.pcap` | Solicitudes y respuestas de PC2 y PC3 vistas desde el servidor |
| `cristian_pc2.pcap` | Consultas de PC2, para medir el RTT en el cliente |
| `cristian_pc3.pcap` | Consultas de PC3 |
| `cristian_jitter.pcap` | Cristian con 50 ± 30 ms de retardo (IO Graph) |
| `berkeley.pcap` | Flujo completo maestro-esclavo, con PC3 lento (80 ± 20 ms) |
| `lamport.pcap` | Los 9 mensajes del chat con su valor de L |
| `vector.pcap` | Los dos envíos concurrentes y la respuesta de PC3 |

Para leer el contenido JSON en Wireshark: clic derecho en un paquete → **Decodificar como…** → el puerto correspondiente → **JSON**.

## Resultados

| Algoritmo | Resultado | Efecto de la latencia |
|---|---|---|
| Cristian | Clientes a menos de 0,2 ms del servidor | Con jitter, el error subió a 25 ms |
| Berkeley | Los tres relojes en la hora promedio | Respuesta del esclavo lento en unos 80 ms, compensada con RTT/2 |
| Lamport | Causalidad cumplida en los 9 mensajes | No cambia el resultado |
| Vectores | [2, 0, 0] ‖ [0, 2, 0]: envíos concurrentes | No cambia el resultado; Wireshark muestra un orden distinto al de envío |

## Uso de IA

El uso de IA se detalla en la sección 11 del [reporte](APE08.pdf).
