# APE 10: Algoritmo de elección de coordinador (Bully)

Práctica 10 de Sistemas Distribuidos. Se implementa en Java el Algoritmo Bully para elegir un nuevo coordinador cuando el actual falla. Cada proceso es un objeto con un ID único y un estado (activo o inactivo), y la simulación registra todos los mensajes ELECTION, OK y COORDINATOR.

- **Reporte:** [APE10.pdf](APE10.pdf)
- **Estudiante:** Ariana Alejandra Córdova Betancourt
- **Código:** [codigo/](codigo)

## Archivos

| Archivo | Qué hace |
|---|---|
| `codigo/parte1/SistemaDistribuido.java` | Parte 1: crea los procesos P1 a P5 y verifica el entorno |
| `codigo/Proceso.java` | Clase `Proceso`: ID, estado, envío de mensajes y lógica de la elección |
| `codigo/Registro.java` | Lleva la cuenta de los mensajes y los muestra en consola |
| `codigo/AlgoritmoBully.java` | Programa principal de las Partes 2, 3 y 4 |

## Requisitos

- Java 17 o superior (se usó OpenJDK 21)

## Ejecución

Partes 2, 3 y 4:

```
cd codigo
javac Proceso.java Registro.java AlgoritmoBully.java
java AlgoritmoBully
```

Parte 1 (va en su propia carpeta porque también define una clase `Proceso`):

```
cd codigo/parte1
javac SistemaDistribuido.java
java SistemaDistribuido
```

## Qué pasa en la simulación

1. Se crean P1 a P5 y P5 queda como coordinador.
2. P5 falla y P2 detecta que no responde.
3. P2 envía ELECTION a P3, P4 y P5. P3 y P4 responden OK; P5 no responde.
4. P3 y luego P4 inician su propia elección. Nadie con ID mayor a P4 responde, así que P4 se proclama coordinador y envía COORDINATOR a P1, P2 y P3.

Con 5 procesos se generan 12 mensajes: 6 ELECTION, 3 OK y 3 COORDINATOR.

## Comparación con más procesos

| Procesos | Mensajes totales | Nuevo coordinador |
|---|---|---|
| 5 | 12 | P4 |
| 10 | 72 | P9 |
| 20 | 342 | P19 |
| 50 | 2352 | P49 |
| 100 | 9702 | P99 |

La cantidad de mensajes crece aproximadamente con el cuadrado del número de procesos, que es la principal desventaja del algoritmo en sistemas grandes.

## Uso de IA

El uso de IA por cada parte de la práctica se detalla en la sección 10 del [reporte](APE10.pdf).
