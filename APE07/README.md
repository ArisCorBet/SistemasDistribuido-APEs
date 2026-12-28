# APE 07: Análisis comparativo de algoritmos de sincronización

Práctica 7 de Sistemas Distribuidos. Es una práctica teórica e individual: se investigan los algoritmos y mecanismos de sincronización de procesos, se comparan en una tabla y se elige el más adecuado para cada tipo de sistema.

- **Reporte:** [APE07.pdf](APE07.pdf)
- **Estudiante:** Ariana Alejandra Córdova Betancourt
- **Código:** sin código, es una práctica de investigación

## Contenido del reporte

1. **Investigación teórica:** condición de carrera, sección crítica, exclusión mutua, espera activa y deadlock; los algoritmos de Peterson y Dekker; semáforos, mutex, monitores y spinlocks; y los algoritmos distribuidos de Lamport y Ricart-Agrawala.
2. **Tabla comparativa:** los ocho mecanismos evaluados según procesos soportados, complejidad, consumo de CPU, escalabilidad, facilidad de implementación y aplicaciones.
3. **Análisis:** el mecanismo más adecuado para sistemas multinúcleo, distribuidos y de tiempo real, con sus ventajas y desventajas.
4. **Preguntas de control, resultados y conclusiones.**

## Resumen de la comparación

| Tipo de sistema | Mecanismo elegido | Motivo |
|---|---|---|
| Multinúcleo | Mutex o monitores (spinlocks para esperas muy cortas) | El hilo que espera se duerme y no gasta CPU |
| Distribuido | Ricart-Agrawala | Necesita 2(N−1) mensajes por entrada, frente a 3(N−1) de Lamport |
| Tiempo real | Mutex con herencia de prioridad | Permite calcular cuánto puede esperar una tarea |

## Fuentes

Las definiciones y comparaciones se apoyan en artículos con DOI publicados desde 2021. La lista completa, en formato IEEE, está al final del [reporte](APE07.pdf).

## Uso de IA

El uso de herramientas de IA (NotebookLM y Claude) se detalla al final del [reporte](APE07.pdf).
