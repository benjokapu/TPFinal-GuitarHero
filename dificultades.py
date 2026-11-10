def dar_notas(archivo: str) -> tuple[list[tuple[float, int, float]], list[float]]:
    """
    Lee un archivo de nivel y devuelve sus notas y sus beats.

    Las líneas de encabezado empiezan con '#' y tienen la forma
    '# clave: valor'. De ellas solo se usa 'beats'; las demás se ignoran.
    Cada nota se devuelve como una tupla (tiempo, carril, duracion).
    Las notas cortas, que no tienen duración en el archivo, quedan
    con duración 0.0.

    Parámetros:
        archivo: ruta del archivo de nivel (.txt).

    Devuelve:
        Una tupla (notas, beats):
        - notas: lista de tuplas (tiempo, carril, duracion), en el orden del archivo.
        - beats: lista con los tiempos de los beats, en segundos.
    """
    with open(archivo, 'r') as f:
        notas = []
        beats = []
        lineas = f.readlines()
        for linea in lineas:
            if linea.startswith("#"):
                clave, valor = linea[1:].split(":", 1)
                if clave.strip() == "beats":
                    beats = [float(beat) for beat in valor.split()]
                continue
            partes = linea.split()
            tiempo = float(partes[0])
            carril = int(partes[1])
            duracion = float(partes[2]) if len(partes) == 3 else 0.0
            notas.append((tiempo, carril, duracion))

    return notas, beats

# [(0.0, 0, 0.0), (0.0, 2, 0.0), (0.25, 1, 0.0), (0.5, 0, 0.0), (0.5, 2, 0.0), (0.5, 4, 0.0)]

def generar_golpes(notas: list) -> list[tuple[float, tuple, float]]:
    """
    Agrupa las notas que ocurren en el mismo instante en golpes.

    Cada golpe reúne todas las notas con el mismo tiempo: guarda ese
    tiempo, los carriles de todas sus notas y la mayor de sus
    duraciones. Requiere que las notas estén ordenadas por tiempo.

    Parámetros:
        notas: lista de tuplas (tiempo, carril, duracion), ordenadas
               por tiempo.

    Devuelve:
        Lista de golpes (tiempo, carriles, duracion), donde carriles es
        una tupla de enteros. Si notas está vacía, devuelve una lista vacía.
    """
    if not notas:
        return []
    
    largo_notas = len(notas)
    golpes = []

    # Posiciones auxiliares con la primera nota para poder comprobar los tiempos iguales y juntar las notas correspondientes.
    aux_tiempo = notas[0][0]
    aux_trastes = [notas[0][1]]
    aux_duracion = notas[0][2]

    # Recorre la lista de notas arrancando en la segunda nota porque la primera nota son los valores auxiales entonces ya la esta contando.
    for i in range(1, largo_notas):
        # Caso donde sean iguales los tiempos
        if notas[i][0] == aux_tiempo :
            aux_trastes.append(notas[i][1])
            if notas[i][2] > aux_duracion :
                aux_duracion = notas[i][2]
        # Casos donde ya son distios los tiempos entonces carga el golpe completo anterior.
        else: 
            golpes.append((aux_tiempo, tuple(aux_trastes), aux_duracion))
            aux_tiempo = notas[i][0]
            aux_trastes = [notas[i][1]]
            aux_duracion = notas[i][2]

    # Esta afuera para casos donde la lista notas tenga longitud 1 y para la ultima nota. 
    golpes.append((aux_tiempo, tuple(aux_trastes), aux_duracion))

    return golpes

def calc_beat_golpe(golpe: tuple, beats: list) -> tuple[float, float]:
    """
    Calcula el beat al que pertenece un golpe y la duración de ese beat.

    El beat del golpe es el último beat menor o igual a su tiempo.
    Si el golpe está antes del primer beat, se usa el primero; si está
    en el último beat o después, se usa el anteúltimo.

    Parámetros:
        golpe: tupla (tiempo, carriles, duracion).
        beats: lista de tiempos de los beats, ordenada y con al menos 2 beats.

    Devuelve:
        Una tupla (tiempo_beat, d), donde d es la duración del beat en segundos.
    """
    tiempo = golpe[0]

    if tiempo < beats[0]:
        return beats[0], beats[1] - beats[0]

    if tiempo >= beats[-1]:
        return beats[-2], beats[-1] - beats[-2]

    for i in range(1, len(beats)):
        if beats[i - 1] <= tiempo < beats[i]:
            return beats[i - 1], beats[i] - beats[i - 1]


