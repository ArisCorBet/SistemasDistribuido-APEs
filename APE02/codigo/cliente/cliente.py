import time
import os
import uuid

# Carpeta de comunicacion: esta al mismo nivel que las carpetas servidor y cliente.
# Se calcula a partir de la ubicacion de este archivo, asi funciona en cualquier computadora.
CARPETA_CODIGO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(CARPETA_CODIGO, "comunicacion")

ARCHIVO_ENTRADA = os.path.join(CARPETA, "entrada_servidor.txt")
ARCHIVO_SALIDA = os.path.join(CARPETA, "salida_servidor.txt")


def buscar_respuesta(id_solicitud):
    # Buscar en el archivo de salida la linea que tiene nuestro identificador
    if not os.path.exists(ARCHIVO_SALIDA):
        return ""
    with open(ARCHIVO_SALIDA, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            if linea.startswith(id_solicitud + "|"):
                return linea.strip().split("|", 1)[1]
    return ""


def iniciar_cliente():
    print("====================================")
    print("       CLIENTE INICIADO")
    print("====================================")

    while True:
        try:
            mensaje = input("\nEscribe un mensaje (o 'salir' para terminar): ")
        except (KeyboardInterrupt, EOFError):
            print("\nCliente finalizado.")
            break

        # Finalizar el programa
        if mensaje.lower() == "salir":
            print("\nCliente finalizado.")
            break

        # Evitar mensajes vacios
        if not mensaje.strip():
            print("Error: el mensaje no puede estar vacio.")
            continue

        # Generar un identificador unico (no se repite aunque se reinicie el cliente)
        id_solicitud = uuid.uuid4().hex[:8]

        # Preparar la solicitud
        solicitud = id_solicitud + "|" + mensaje

        try:
            # Agregar el mensaje al final del archivo de entrada
            os.makedirs(CARPETA, exist_ok=True)
            with open(ARCHIVO_ENTRADA, "a", encoding="utf-8") as archivo:
                archivo.write(solicitud + "\n")

            print("\nSolicitud enviada:")
            print("ID:", id_solicitud)
            print("Mensaje:", mensaje)

            # Esperar la respuesta correspondiente (simula la latencia de la red)
            tiempo_inicio = time.time()
            respuesta = ""

            while time.time() - tiempo_inicio < 10:
                respuesta = buscar_respuesta(id_solicitud)
                if respuesta:
                    break
                time.sleep(0.5)

            # Mostrar la respuesta recibida
            if respuesta:
                print("\nRespuesta recibida:")
                print("ID:", id_solicitud)
                print("Resultado:", respuesta)
            else:
                print("\nNo se recibio respuesta del servidor.")
                print("Verifica que el servidor este ejecutandose.")

        except OSError as error:
            print("\nError al acceder a los archivos:", error)


if __name__ == "__main__":
    iniciar_cliente()