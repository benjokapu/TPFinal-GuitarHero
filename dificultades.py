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

# [(0.0, 0, 0.0), (0.0, 2, 0.0), (0.25, 1, 0.0), (0.5, 0, 0.0), (0.5, 2, 0.0), (0.5, 4, 0.0)]

# def generar_golpes(notas: list) -> list[tuple[float, tuple, float]]:
#     """
#     """
#     golpes = []
#     for i in range(1, len(notas)):
#         notas[i]
        
#         # Arranco en la segunda nota. 


#         if i != 0 and i == 1: # Si es la segunda nota, quiero que chequee si tiene el mismo tiempo que el primero. en caso de que si, unirlos en un solo golpe. en caso de que no, agregar el primero a la lista de golpes.
#             gol = []

#         else: #
