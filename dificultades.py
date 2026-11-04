def dar_notas(archivo: str) -> list[tuple[float, int, float]]:
    """
    Lee un archivo de nivel y devuelve sus notas.

    Ignora las líneas de encabezado (las que empiezan con '#').
    Cada nota se devuelve como una tupla (tiempo, carril, duracion).
    Las notas cortas, que no tienen duración en el archivo, quedan
    con duración 0.0.

    Parámetros:
        archivo: ruta del archivo de nivel (.txt).

    Devuelve:
        Lista de tuplas (tiempo, carril, duracion), en el orden del archivo.
    """
    with open(archivo, 'r') as f:
        notas = []
        lineas = f.readlines()
        for linea in lineas:
            if linea.startswith("#"):
                continue
            partes = linea.split()
            tiempo = float(partes[0])
            carril = int(partes[1])
            duracion = float(partes[2]) if len(partes) == 3 else 0.0
            notas.append((tiempo, carril, duracion))

    return notas


# def generar_golpes(notas: list) -> list[tuple[float, tuple, float]]:
#     """
#     """
#     golpes = []
#     for i in range(len(notas)):
#         notas[i]
#         j = i + 1
#         while notas[i][0] == notas[j][0] :
