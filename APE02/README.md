# APE 02: Comunicación cliente–servidor con archivos

Práctica 2 de Sistemas Distribuidos. Un servidor y un cliente, desarrollados por separado, se comunican únicamente a través de dos archivos de texto.

- **Reporte:** [APE02.pdf](APE02.pdf)
- **Estudiante:** Ariana Alejandra Córdova Betancourt

## Cómo funciona

El cliente escribe cada mensaje en `entrada_servidor.txt` con el formato `identificador|mensaje`. El servidor revisa ese archivo cada medio segundo, convierte los mensajes nuevos a mayúsculas y guarda la respuesta en `salida_servidor.txt` con el mismo identificador. El cliente busca la línea que tiene su identificador y muestra el resultado.

El cliente no conoce el código del servidor: solo sabe dónde están los dos archivos y qué formato usan.

## Estructura

```
codigo/
├── servidor/
│   └── servidor.py
├── cliente/
│   └── cliente.py
└── comunicacion/          ← los archivos .txt se crean al ejecutar
```

La carpeta `comunicacion` está fuera de las carpetas del servidor y del cliente, como pide la guía de la práctica.

## Requisitos

- Python 3
- No usa librerías externas (solo `os`, `time` y `uuid`)

## Ejecución

1. Clonar el repositorio y entrar a la carpeta del código:

   ```
   git clone https://github.com/ArisCorBet/SistemasDistribuido-APEs.git
   cd SistemasDistribuido-APEs/APE02/codigo
   ```

2. En una terminal, iniciar el servidor:

   ```
   python3 servidor/servidor.py
   ```

3. En otra terminal, desde la misma carpeta, iniciar el cliente:

   ```
   python3 cliente/cliente.py
   ```

4. Escribir mensajes en el cliente. Con `salir` se cierra el cliente y con `Ctrl+C` se detiene el servidor.

5. Para ver cómo se llenan los archivos:

   ```
   cat comunicacion/entrada_servidor.txt
   cat comunicacion/salida_servidor.txt
   ```

En Windows se usa `python` en lugar de `python3`, y `type` en lugar de `cat`.

## Ejemplo

```
Escribe un mensaje (o 'salir' para terminar): hola mundo

Solicitud enviada:
ID: c84228dc
Mensaje: hola mundo

Respuesta recibida:
ID: c84228dc
Resultado: HOLA MUNDO
```

## Empezar desde cero

Para borrar los mensajes anteriores, con el servidor detenido:

```
rm comunicacion/*.txt
```

El servidor vuelve a crear los archivos vacíos la próxima vez que se ejecute.
