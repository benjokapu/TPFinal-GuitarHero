import csv
from datetime import datetime

def obtener_record(cancion, dificultad):
    record = 0
    with open("puntajes.csv", "r", newline="") as p:
        lector = csv.reader(p)
        next(lector, None)
        for fila in lector:
            if len(fila) == 5 and fila[0] == cancion and fila[1] == dificultad:
                if fila[2].isdigit():
                    record = max(record, int(fila[2]))

    return record

def guardar_puntaje(cancion, dificultad, puntaje, precision):
    if puntaje > obtener_record(cancion, dificultad):
        es_record = True

    with open("puntajes.csv", "a", newline="") as p:
        escritor = csv.writer(p)
        escritor.writerow(["cancion", "dificultad", "puntaje", "precision", "fecha"])
        fecha = datetime.now().strftime("%Y-%m-%D-%H:%M")
        escritor.writerow(cancion, dificultad, puntaje, f"{precision:.3}", fecha)

    return es_record

if __name__ == "__main__":
    pass