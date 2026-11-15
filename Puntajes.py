import os
import csv
from datetime import datetime

def obtener_record(cancion, dificultad):
    """
    Devuelve el record de una cancion en una dificultad: el mayor puntaje registrado
    en puntajes.csv para esa combinacion. Si el archivo no existe o no hay partidas
    de esa cancion y dificultad, devuelve 0. Ignora las filas mal formadas.

    Entrada:
        cancion: El nombre del archivo wav de la cancion (por ejemplo: believer.wav)
        dificultad: La dificultad: "facil", "medio", "dificil" o "experto"
    Salida:
        record: El mayor puntaje de esa cancion y dificultad (0 si no hay ninguno)
    """
    record = 0
    try:
        with open("puntajes.csv", "r", newline="", encoding="utf-8") as p:
            lector = csv.reader(p)
            next(lector, None)
            for fila in lector:
                if len(fila) == 5 and fila[0] == cancion and fila[1] == dificultad:
                    if fila[2].isdigit():
                        record = max(record, int(fila[2]))
    except FileNotFoundError:
        pass

    return record

def guardar_puntaje(cancion, dificultad, puntaje, precision):
    """
    Agrega una partida terminada al final de puntajes.csv, con la fecha y hora
    actuales. Si el archivo no existe, lo crea con la fila de encabezado.
    Devuelve si el puntaje supera el record anterior de esa cancion y dificultad.

    Entrada:
        cancion: El nombre del archivo wav de la cancion
        dificultad: La dificultad: "facil", "medio", "dificil" o "experto"
        puntaje: El puntaje de la partida
        precision: La precision de la partida, un numero entre 0 y 1
    Salida:
        es_record: True si el puntaje supera el record anterior, False si no
    """
    if puntaje > obtener_record(cancion, dificultad):
        es_record = True
    else:
        es_record = False

    existe_archivo = os.path.exists("puntajes.csv")
    with open("puntajes.csv", "a", newline="", encoding="utf-8") as p:
        escritor = csv.writer(p)
        if not existe_archivo:
            escritor.writerow(["cancion", "dificultad", "puntaje", "precision", "fecha"])
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        escritor.writerow([cancion, dificultad, puntaje, f"{precision:.3f}", fecha])

    return es_record