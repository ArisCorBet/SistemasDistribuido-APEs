# APE 11: Tolerancia a fallas bizantinas (BFT)

Práctica 11 de Sistemas Distribuidos. Sobre una copia del agregador de noticias del proyecto final se agregó un módulo `consenso` con cuatro nodos en Java, cada uno en su propio contenedor Docker. Los nodos eligen un coordinador con el algoritmo Bully y después votan si se aprueba la publicación de una noticia clasificada. Luego se convierten algunos nodos en bizantinos para ver cuándo se pierde el consenso.

- **Reporte:** [APE11.pdf](APE11.pdf)
- **Estudiante:** Ariana Alejandra Córdova Betancourt
- **Código:** [repositorio APE11](https://github.com/ArisCorBet/APE11), carpeta [`consenso/`](https://github.com/ArisCorBet/APE11/tree/main/consenso)

## Archivos principales del módulo

| Archivo | Qué hace |
|---|---|
| `consenso/src/main/java/consenso/ConsensoApp.java` | Servidor HTTP de cada nodo y sus rutas (`/consenso/*`, `/bully/*`, `/estado`) |
| `consenso/src/main/java/consenso/BullyEngine.java` | Elección del coordinador con Bully |
| `consenso/src/main/java/consenso/VotingEngine.java` | Votación, modo bizantino y detección de votos contradictorios |
| `consenso/scripts/rondas.sh` | Envía varias rondas seguidas y guarda los resultados en un CSV |

## Cómo funciona la votación

- La decisión es aprobar la publicación de una noticia. Un nodo honesto vota SI si la noticia tiene título, una de las ocho categorías del sistema y una confianza del clasificador de al menos 0,5.
- Cada nodo envía su voto a los otros tres y a sí mismo. El coordinador decide con un quórum de 3 votos iguales.
- Un nodo bizantino ignora la noticia y envía SI a los nodos pares y NO a los impares.
- Para detectar a los nodos que mienten, el coordinador compara lo que cada nodo dice haber recibido. No usa la lista de nodos marcados como bizantinos.

## Ejecución

```
git clone https://github.com/ArisCorBet/APE11.git
cd APE11
docker compose up -d --build
```

Los nodos quedan publicados en los puertos 9101 a 9104. Para activar el modo bizantino en un nodo, por ejemplo el 2:

```
curl -X POST http://localhost:9102/consenso/modo -H 'Content-Type: application/json' -d '{"bizantino": true}'
```

Para ejecutar seis rondas y guardar los resultados:

```
bash consenso/scripts/rondas.sh f2 6
```

## Resultados

| Nodos bizantinos | ¿Se cumple N ≥ 3f + 1? | Rondas con consenso de los nodos honestos | Nodos detectados |
|---|---|---|---|
| 0 | Sí | 6 de 6 | Ninguno |
| 1 (nodo 2) | Sí (4 ≥ 4) | 6 de 6 | Nodo 2 |
| 2 (nodos 2 y 3) | No (harían falta 7 nodos) | 0 de 6 | Nodos 2 y 3 |

Con cuatro nodos, el sistema tolera un nodo bizantino. Con dos, los nodos honestos dejan de coincidir, aunque el sistema sigue identificando a los que mienten.

## Uso de IA

El uso de IA (Claude y OpenCode) por cada parte se detalla en la sección 8 del [reporte](APE11.pdf).
