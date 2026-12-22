import time
import os

# Carpeta de comunicacion: esta al mismo nivel que las carpetas servidor y cliente.
# Se calcula a partir de la ubicacion de este archivo, asi funciona en cualquier computadora.
CARPETA_CODIGO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(CARPETA_CODIGO, "comunicacion")

ARCHIVO_ENTRADA = os.path.join(CARPETA, "entrada_servidor.txt")
ARCHIVO_SALIDA = os.path.join(CARPETA, "salida_servidor.txt")


def preparar_archivos():
    # Crear la carpeta y los archivos si todavia no existen
    os.makedirs(CARPETA, exist_ok=True)
    for ruta in (ARCHIVO_ENTRADA, ARCHIVO_SALIDA):
        if not os.path.exists(ruta):
            open(ruta, "w", encoding="utf-8").close()


def cargar_procesados():
    # Leer las respuestas ya guardadas para no repetir mensajes si el servidor se reinicia
    procesados = set()
    with open(ARCHIVO_SALIDA, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            if "|" in linea:
                procesados.add(linea.split("|", 1)[0])
    return procesados


def iniciar_servidor():
    preparar_archivos()
    procesados = cargar_procesados()

    print("Servidor iniciado correctamente.")
    print("Esperando mensajes del cliente...\n")

    try:
        while True:
            try:
                # Leer todas las lineas del archivo de entrada
                with open(ARCHIVO_ENTRADA, "r", encoding="utf-8") as archivo:
                    lineas = archivo.readlines()

                for linea in lineas:
                    # Ignorar lineas incompletas (el cliente todavia las esta escribiendo)
                    if not linea.endswith("\n"):
                        continue

                    linea = linea.strip()
                    if "|" not in linea:
                        continue

                    identificador, mensaje = linea.split("|", 1)

                    # Procesar solamente solicitudes nuevas y con texto
                    if identificador in procesados or not mensaje.strip():
                        continue

                    print("Mensaje recibido:", mensaje)

                    # Procesar el mensaje
                    respuesta = mensaje.upper()

                    # Agregar la respuesta al final del archivo de salida
                    with open(ARCHIVO_SALIDA, "a", encoding="utf-8") as archivo:
                        archivo.write(identificador + "|" + respuesta + "\n")

                    procesados.add(identificador)
                    print("Respuesta enviada:", respuesta, "\n")

            except FileNotFoundError:
                # Si alguien borra un archivo mientras el servidor corre, se vuelve a crear
                preparar_archivos()

            except OSError as error:
                print("Error al acceder a los archivos:", error)

            # Revisar nuevamente despues de un intervalo
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nServidor detenido.")


if __name__ == "__main__":
    iniciar_servidor()