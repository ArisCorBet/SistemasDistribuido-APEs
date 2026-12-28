# APE 06: Microservicios con RabbitMQ y Spring Boot

Práctica 6 de Sistemas Distribuidos y Parte 2 del sistema de monitoreo de flota logística, que empieza en el [APE05](../APE05). Una aplicación Spring Boot consume las colas de RabbitMQ que llena el servicio puente, guarda la telemetría, reenvía las alertas a una cola de notificaciones y expone una API REST con el estado de la flota. La prueba se hizo con dos computadoras conectadas por un router.

- **Reporte:** [APE06.pdf](APE06.pdf)
- **Integrantes:** Wagner Balcazar, Ariana Alejandra Córdova Betancourt, Cristian Tomala, Jasiel Quezada
- **Repositorio del grupo:** [ArisCorBet/APE6_SD](https://github.com/ArisCorBet/APE6_SD)
- **Video:** [Video APE 6](https://drive.google.com/drive/folders/13NJdpEpn0sjoX-yNcwNT5OYWPeUxURm2)

## Cómo funciona

```
Computadora A (192.168.31.206)                         Computadora B (192.168.31.16)
┌──────────────────────────────────────┐              ┌────────────────────────────────┐
│ sensor_simulador.py → Mosquitto      │              │ fleet-monitor (Spring Boot)    │
│ mqtt_rabbitmq_bridge.py → RabbitMQ   │ ──AMQP 5672─►│  GpsConsumer, AlertConsumer    │
│   exchange.fleet (direct)            │              │  base H2 en memoria            │
│   ├─ gps.routing  → cola.gps.telemetria             │  API REST en el puerto 8080    │
│   ├─ temp.alert   → cola.alertas.temperatura        └────────────────────────────────┘
│   └─ fuel.routing → cola.combustible.nivel
│ cola.notificaciones ◄── alertas reenviadas por Spring Boot
└──────────────────────────────────────┘
```

1. El **puente** (`mqtt_rabbitmq_bridge.py`) recibe la telemetría por MQTT y la publica en el exchange directo `exchange.fleet`. Cada mensaje lleva una routing key, y los bindings la conectan con su cola: todo el GPS va a `cola.gps.telemetria`, y de la temperatura y el combustible solo las alertas.
2. `RabbitMQConfig.java` declara el mismo exchange, las colas durables y los bindings al arrancar la aplicación.
3. `GpsConsumer` lee `cola.gps.telemetria` y guarda cada mensaje. `AlertConsumer` lee las dos colas de alertas, las guarda y las reenvía a `cola.notificaciones`.
4. `FleetController` expone el estado de la flota a partir de lo guardado en H2.

## Estructura

```
codigo/
├── docker-compose.yml               ← Mosquitto y RabbitMQ (computadora A)
├── mosquitto/config/mosquitto.conf
├── sensor_simulador.py              ← de la Parte 1
├── mqtt_rabbitmq_bridge.py          ← puente con exchange, routing keys y bindings
├── requirements.txt
└── fleet-monitor/                   ← Spring Boot (computadora B)
    └── src/main/java/com/fleet/monitor/
        ├── config/RabbitMQConfig.java
        ├── consumer/GpsConsumer.java
        ├── consumer/AlertConsumer.java
        ├── controller/FleetController.java
        ├── model/  repository/  service/
        └── FleetMonitorApplication.java
```

## API REST

| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/api/fleet/status` | Total de vehículos, alertas activas, total de mensajes y hora |
| GET | `/api/fleet/vehicle/{id}/telemetria` | Mensajes guardados de un vehículo, del más reciente al más antiguo |

## Requisitos

- **Computadora A:** Docker y Docker Compose, Python 3 con `paho-mqtt` y `pika`
- **Computadora B:** Java 17 o superior (el proyecto incluye Maven Wrapper)
- Las dos computadoras en la misma red local

## Ejecución

**En la computadora A:**

1. Levantar los brokers:

   ```
   cd SistemasDistribuido-APEs/APE06/codigo
   docker compose up -d
   ```

2. El código usa el usuario `admin` con contraseña `admin123`, pero `docker-compose.yml` no lo crea. Crearlo una vez, con RabbitMQ ya encendido:

   ```
   docker exec rabbitmq_broker rabbitmqctl add_user admin admin123
   docker exec rabbitmq_broker rabbitmqctl set_user_tags admin administrator
   docker exec rabbitmq_broker rabbitmqctl set_permissions -p / admin ".*" ".*" ".*"
   ```

3. Instalar las dependencias y ejecutar, en dos terminales, el puente y el simulador:

   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python3 mqtt_rabbitmq_bridge.py
   python3 sensor_simulador.py
   ```

**En la computadora B:**

4. En `fleet-monitor/src/main/resources/application.properties`, cambiar `spring.rabbitmq.host=localhost` por la IP de la computadora A.

5. Ejecutar la aplicación:

   ```
   cd fleet-monitor
   ./mvnw spring-boot:run
   ```

6. Consultar la API desde el navegador: `http://<IP de la computadora B>:8080/api/fleet/status`.

Para probar todo en una sola computadora, se dejan las direcciones en `localhost`.

## Resultados

En la prueba del reporte, la consola de RabbitMQ mostró dos conexiones, la del puente en la computadora A y la de Spring Boot desde la B (192.168.31.16). Spring Boot recibió el GPS y las alertas de temperatura y combustible, y reenvió las alertas a `cola.notificaciones`, que quedó con 2 mensajes. La API respondió:

```json
{ "totalVehicles": 3, "activeAlerts": 2, "totalMensajes": 7 }
```

## Uso de IA

El uso de herramientas de IA generativa se detalla en la sección 11 del [reporte](APE06.pdf).
