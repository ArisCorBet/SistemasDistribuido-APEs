# APE 05: Capa IoT con MQTT, SQLite y un puente hacia RabbitMQ

Práctica 5 de Sistemas Distribuidos y Parte 1 del sistema de monitoreo de flota logística, que se completa en el [APE06](../APE06). Tres vehículos simulados publican su telemetría por MQTT, un suscriptor la guarda en SQLite y detecta alertas, y un servicio puente envía el GPS y las alertas a colas de RabbitMQ.

- **Reporte:** [APE05.pdf](APE05.pdf)
- **Integrantes:** Ariana Alejandra Córdova Betancourt, Cristian Tomala, Wagner Balcazar
- **Repositorio del grupo:** [ArisCorBet/APE6_SD](https://github.com/ArisCorBet/APE6_SD), carpeta `practica_mqtt`, que tiene el código de las dos partes

## Cómo funciona

```
sensor_simulador.py ──MQTT──► Mosquitto ──► suscriptor_sqlite.py ──► telemetria.db
   (VH-001..003)            (puerto 1883) │                          + alertas en consola
                                          │
                                          └──► mqtt_rabbitmq_bridge_parte1.py ──AMQP──► RabbitMQ
                                                                                (puerto 5672)
```

1. El **simulador** publica cada 5 segundos los datos de un vehículo, rotando entre VH-001, VH-002 y VH-003. Envía un JSON por sensor a `flota/{vehiculo}/gps`, `flota/{vehiculo}/temperatura` y `flota/{vehiculo}/combustible`.
2. El **suscriptor** escucha `flota/+/gps`, `flota/+/temperatura` y `flota/+/combustible`, guarda cada lectura en su tabla de SQLite (`gps_data`, `temp_data` y `fuel_data`) y muestra una alerta cuando la temperatura pasa de 4 °C o el combustible baja del 20 %.
3. El **puente** escucha `flota/#`. Todas las lecturas de GPS van a `cola.gps.telemetria`. De la temperatura y el combustible solo envía las alertas, marcadas como `TEMP_ALERT` o `FUEL_LOW`, a `cola.alertas.temperatura` y `cola.combustible.nivel`. Las tres colas son durables y los mensajes, persistentes.

## Estructura

```
codigo/
├── docker-compose.yml           ← Mosquitto y RabbitMQ
├── mosquitto/config/mosquitto.conf
├── sensor_simulador.py
├── suscriptor_sqlite.py
├── mqtt_rabbitmq_bridge_parte1.py
├── consumidor_rabbitmq.py       ← consumidor de prueba de las colas
└── requirements.txt
```

## Requisitos

- Python 3
- Docker y Docker Compose
- Librerías: `paho-mqtt` y `pika`
- `sqlite3`, para consultar la base de datos (opcional)

## Ejecución

1. Clonar el repositorio e instalar las dependencias:

   ```
   git clone https://github.com/ArisCorBet/SistemasDistribuido-APEs.git
   cd SistemasDistribuido-APEs/APE05/codigo
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Levantar los brokers. Los puertos 1883, 9001, 5672 y 15672 deben estar libres:

   ```
   docker compose up -d
   ```

3. Probar Mosquitto en dos terminales:

   ```
   docker exec -it mosquitto_broker mosquitto_sub -h localhost -t "prueba/hola"
   docker exec -it mosquitto_broker mosquitto_pub -h localhost -t "prueba/hola" -m "Hola MQTT"
   ```

4. En tres terminales, con el entorno activado y en este orden:

   ```
   python3 suscriptor_sqlite.py
   python3 mqtt_rabbitmq_bridge_parte1.py
   python3 sensor_simulador.py
   ```

5. Revisar los resultados:
   - Colas: http://localhost:15672, con usuario `guest` y contraseña `guest`, pestaña **Queues and Streams**.
   - Base de datos: `sqlite3 telemetria.db "SELECT COUNT(*) FROM temp_data;"`

Si se ejecuta `consumidor_rabbitmq.py`, los mensajes salen de las colas apenas llegan y RabbitMQ las muestra vacías.

## Resultados

En la prueba del reporte, con los tres scripts funcionando varios minutos, las colas acumularon:

| Cola | Mensajes |
|---|---|
| `cola.gps.telemetria` | 155 |
| `cola.alertas.temperatura` | 47 |
| `cola.combustible.nivel` | 18 |

La cola de GPS recibe todas las lecturas, y las de alertas solo las que pasan el umbral. Como el simulador genera temperaturas entre -5 y 8 °C, alrededor de 3 de cada 10 lecturas superan los 4 °C.

## Uso de IA

El uso de herramientas de IA generativa se detalla en la sección de declaración de IA del [reporte](APE05.pdf).
