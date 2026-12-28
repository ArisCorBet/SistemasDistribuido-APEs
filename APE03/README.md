# APE 03: Sincronización de procesos con mutex y semáforos

Práctica 3 de Sistemas Distribuidos. Cinco problemas clásicos de concurrencia, cada uno resuelto en su propio microservicio Spring Boot, con un API Gateway y una interfaz en React para ver las simulaciones.

- **Reporte:** [APE03.pdf](APE03.pdf)
- **Integrantes:** Wagner Balcazar, Ariana Alejandra Córdova Betancourt, Cristian Tomala, Jasiel Quezada
- **Código:** [repositorio del grupo](https://github.com/WagnerBalcazar/APE3-SISTEMAS-DISTRIBUIDOS/tree/develop/sistemas-distribuidos-practica), rama `develop`
- **Video:** [demostración en YouTube](https://youtu.be/vsC7aYxq5m8)

## Ejercicios

| # | Problema | Mecanismo | Qué garantiza |
|---|---|---|---|
| 1 | Estacionamiento de 4 espacios con 10 vehículos | Semáforo contador inicializado en 4 | Nunca hay más de 4 vehículos dentro; los demás esperan a que se libere un lugar |
| 2 | Cajero compartido: dos retiros y un depósito sobre la misma cuenta | Mutex (`ReentrantLock`) en un servicio único | Solo una operación modifica el saldo a la vez, así que el saldo final siempre es el mismo |
| 3 | Almacén de 5 piezas con productores y consumidores | Semáforos de espacios libres y ocupados, más un mutex para la cola | Nadie produce con el almacén lleno ni consume con el almacén vacío |
| 4 | Puente de un solo sentido a la vez | `ReentrantLock` con `Condition` y contadores por dirección | Pueden cruzar varios vehículos del mismo sentido, pero nunca de sentidos opuestos |
| 5 | Centro de impresión: diseño, revisión e impresión | Tres semáforos inicializados en 1, 0 y 0 | Cada documento pasa siempre por las tres etapas en ese orden |

## Arquitectura

```
React (5173) ──► API Gateway (3000) ──► microservicio-1 … microservicio-5 (3001-3005)
```

- **Frontend:** React con Vite.
- **Backend:** Java 17 y Spring Boot. El gateway reenvía cada petición al microservicio que corresponde.
- **Infraestructura:** Docker Compose levanta el frontend, el gateway y los cinco microservicios.

## Ejecución

```
git clone -b develop https://github.com/WagnerBalcazar/APE3-SISTEMAS-DISTRIBUIDOS.git
cd APE3-SISTEMAS-DISTRIBUIDOS/sistemas-distribuidos-practica
docker compose up --build
```

Luego se abre `http://localhost:5173`. El gateway responde en `http://localhost:3000`, y `GET /health` sirve para comprobar que está activo.

## Uso de IA

El uso de herramientas de IA generativa se detalla en la sección 11 del [reporte](APE03.pdf).
