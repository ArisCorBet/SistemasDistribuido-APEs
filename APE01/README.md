# APE 01: Análisis colaborativo de arquitecturas distribuidas

Práctica 1 de Sistemas Distribuidos. Práctica de análisis, sin código: el grupo comparó las cuatro arquitecturas principales de un sistema distribuido y eligió una para un caso de estudio.

- **Reporte:** [APE01.pdf](APE01.pdf)
- **Integrantes:** Tayron Fernando Morales Villamagua, Ariana Alejandra Córdova Betancourt, Jorge Luis Luzuriaga Betancourt, Emilio Ramiro Jaramillo

## Qué se hizo

| Fase | Actividad |
|---|---|
| 1. Investigación | Cada integrante investigó una arquitectura y completó su parte de la matriz de análisis. El grupo dibujó los diagramas en draw.io. |
| 2. Socialización | Cada grupo expuso su arquitectura y entre todos se completó una matriz comparativa con los aportes de siete grupos. |
| 3. Caso de estudio | Se eligió y justificó la arquitectura para el sistema de recepción de materia prima de un ingenio azucarero. |
| 4. Conclusiones | Cada integrante escribió sus conclusiones y se respondieron las preguntas de control. |

## Arquitecturas comparadas

| Arquitectura | Estructura | Ventaja principal | Desventaja principal | Ejemplo |
|---|---|---|---|---|
| Cliente-servidor | Clientes que piden y un servidor central que responde | Los datos y el mantenimiento están en un solo lugar | Si el servidor falla o se satura, los clientes se quedan sin servicio | Banca en línea |
| Peer-to-peer | Nodos iguales que comparten recursos entre sí | Sigue funcionando aunque se caiga un nodo | Los nodos entran y salen de la red con frecuencia | BitTorrent, Gnutella |
| Multicapa | Capas de presentación, lógica de negocio y datos | Cada capa se mantiene y se prueba por separado | Cada petición atraviesa varias capas y suma latencia | Sistema de facturación |
| Microservicios | Servicios pequeños e independientes detrás de un API Gateway | Cada servicio se despliega y escala por su cuenta | Más complejidad de operación y de manejo de datos | Amazon, Uber |

## Caso de estudio

La recepción de materia prima de un ingenio azucarero no puede detenerse cuando se corta el enlace con el centro de datos. Se eligió una **arquitectura multicapa con un nodo servidor-cliente local** en la planta:

- Ese nodo atiende a las estaciones de pesaje como servidor y se conecta al centro de datos como cliente, así que la planta no depende del enlace remoto.
- Si se cae la conexión, la planta pasa a modo asincrónico y guarda las transacciones en una base de datos local. Al volver la red, se sincronizan con el sistema central.
- Aprovecha la red local que ya existe, sin rehacer los sistemas de la empresa.
