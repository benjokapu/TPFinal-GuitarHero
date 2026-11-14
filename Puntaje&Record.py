import os
import csv
from datetime import datetime

def obtener_record(cancion, dificultad):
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
    if puntaje > obtener_record(cancion, dificultad):
        es_record = True
    else:
        es_record - False

    existe_archivo = os.path.exists("puntajes.csv")
    with open("puntajes.csv", "a", newline="", encoding="utf-8") as p:
        escritor = csv.writer(p)
        if not existe_archivo:
            escritor.writerow(["cancion", "dificultad", "puntaje", "precision", "fecha"])
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        escritor.writerow(cancion, dificultad, puntaje, f"{precision:.3f}", fecha)

    return es_record