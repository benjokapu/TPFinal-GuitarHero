"""
Generación de las dificultades difícil, medio y fácil a partir de los golpes.

Implementa los pasos de la consigna: del 1 al 6.
"""

from niveles.golpes import calc_beat_golpe, calc_importancia


DIFICULTADES = {
    "dificil": {"S": 1/4, "max_carriles": 2, "H": 1/4},
    "medio":   {"S": 1/2, "max_carriles": 2, "H": 1/2},
    "facil":   {"S": 1,   "max_carriles": 1, "H": 1/4},
}


# PASO 1: separación mínima
def separacion_minima(golpes: list, beats: list, dif_llegada: str) -> list:
    """
    Paso 1: descarta los golpes que quedan demasiado cerca de otros.

    Recorre los golpes de más a menos importante (ante empate, por tiempo)
    y acepta cada uno solo si está a S × d − 0.01 segundos o más de todos
    los golpes ya aceptados, donde d es la duración de su beat.

    Parámetros:
        golpes: lista de golpes (tiempo, carriles, duracion).
        beats: lista de tiempos de los beats.
        dif_llegada: dificultad a generar ("dificil", "medio" o "facil").

    Devuelve:
        Lista de los golpes que quedan, ordenada por tiempo.
    """
    # calcula importancias de cada golpe y las guarda en una lista
    importa = []
    for golpe in golpes:
        importa.append(calc_importancia(golpe, beats))

    # matchea la importancia con su golpe.
    importancias = []
    for impor, golpe in zip(importa, golpes):
        importancias.append((impor, golpe))

    importancias.sort()

    # define cuales quedan.
    quedan = []
    for impor, golpe in importancias:
        _, duracion = calc_beat_golpe(golpe, beats)
        distancia_min = (DIFICULTADES[dif_llegada]["S"] * duracion) - 0.01

        lejos_de_todos = True
        for aceptado in quedan:
            if abs(golpe[0] - aceptado[0]) < distancia_min:
                lejos_de_todos = False
                break

        if lejos_de_todos:
            quedan.append(golpe)

    # ordena los que quedan por tiempo. 
    quedan.sort()
    return quedan


# Corridas (usadas en los pasos 2 y 3)
def sigue_la_corrida(golpe_anterior: tuple, golpe_actual: tuple, beats: list, separacion: float) -> bool:
    """
    Indica si golpe_actual continúa la corrida de golpe_anterior.

    Dos golpes seguidos están en la misma corrida si la distancia entre
    ellos es separacion × d segundos, con un margen de 0.01 s para arriba
    o para abajo, donde d es la duración del beat del golpe anterior.

    Parámetros:
        golpe_anterior: golpe (tiempo, carriles, duracion) que va antes.
        golpe_actual: golpe (tiempo, carriles, duracion) que va después.
        beats: lista de tiempos de los beats.
        separacion: distancia entre golpes de la corrida, en beats.

    Devuelve:
        True si el golpe actual sigue la corrida, False si no.
    """
    _, duracion_anterior = calc_beat_golpe(golpe_anterior, beats)
    distancia_plus = (separacion * duracion_anterior) + 0.01
    distancia_menos = (separacion * duracion_anterior) - 0.01

    distancia = golpe_actual[0] - golpe_anterior[0]

    return distancia_menos <= distancia <= distancia_plus


def corridas(golpes: list, beats: list, separacion: float) -> list:
    """
    Separa los golpes en corridas.

    Un golpe sigue la corrida del anterior si están a separacion × d
    segundos (con margen de 0.01 s). Si no, empieza una corrida nueva.
    Los golpes sueltos forman una corrida de 1.

    Parámetros:
        golpes: lista de golpes (tiempo, carriles, duracion), ordenada por tiempo.
        beats: lista de tiempos de los beats.
        separacion: distancia entre golpes de la corrida, en beats.

    Devuelve:
        Lista de corridas, donde cada corrida es una lista de golpes.
    """
    if not golpes:
        return []

    lista_corridas = []
    corrida_actual = [golpes[0]]

    for i in range(1, len(golpes)):
        if sigue_la_corrida(golpes[i - 1], golpes[i], beats, separacion):
            corrida_actual.append(golpes[i])
        else:
            lista_corridas.append(corrida_actual)
            corrida_actual = [golpes[i]]

    lista_corridas.append(corrida_actual)

    return lista_corridas


# PASO 2: corridas alternadas
def promedio_importancia(golpes: list, beats: list) -> float:
    """
    Calcula el promedio de importancia de una lista de golpes.

    Parámetros:
        golpes: lista de golpes (tiempo, carriles, duracion), no vacía.
        beats: lista de tiempos de los beats.

    Devuelve:
        El promedio de las importancias de los golpes.
    """
    total = sum(calc_importancia(golpe, beats) for golpe in golpes)
    return total / len(golpes)


def proporcion_especiales(golpes: list) -> float:
    """
    Calcula qué proporción de los golpes son acordes o notas largas.

    Parámetros:
        golpes: lista de golpes (tiempo, carriles, duracion), no vacía.

    Devuelve:
        Cantidad de golpes con más de un carril o duración mayor que 0,
        dividida por la cantidad total de golpes.
    """
    especiales = 0
    for golpe in golpes:
        if len(golpe[1]) > 1 or golpe[2] > 0:
            especiales += 1
    return especiales / len(golpes)


def corridas_alternadas(golpes: list, beats: list, dif_llegada: str) -> list:
    """
    Paso 2: en cada corrida de 3 o más golpes, deja solo los impares o los pares.

    Se elige la opción con menor promedio de importancia. Si empatan, la de
    mayor proporción de acordes o notas largas. Si siguen empatadas, la A
    (golpes 1.º, 3.º, 5.º...). Las corridas de 1 o 2 golpes no se modifican.

    Parámetros:
        golpes: lista de golpes que quedaron del paso 1, ordenada por tiempo.
        beats: lista de tiempos de los beats.
        dif_llegada: dificultad a generar ("dificil", "medio" o "facil").

    Devuelve:
        Lista de los golpes que quedan, ordenada por tiempo.
    """
    resultado = []

    for corrida in corridas(golpes, beats, DIFICULTADES[dif_llegada]["S"]):
        if len(corrida) < 3:
            resultado.extend(corrida)
            continue

        opcion_a = corrida[0::2]
        opcion_b = corrida[1::2]

        promedio_a = promedio_importancia(opcion_a, beats)
        promedio_b = promedio_importancia(opcion_b, beats)

        if promedio_a < promedio_b:
            elegida = opcion_a
        elif promedio_b < promedio_a:
            elegida = opcion_b
        elif proporcion_especiales(opcion_b) > proporcion_especiales(opcion_a):
            elegida = opcion_b
        else:
            elegida = opcion_a

        resultado.extend(elegida)

    return resultado


# PASO 3: respiro (solo difícil)
def respiro(golpes: list, beats: list) -> list:
    """
    Paso 3 (solo difícil): elimina el 8.º, 16.º, 24.º... golpe de cada
    corrida de golpes separados por 1/2 beat.

    Así nunca quedan más de 7 golpes seguidos a 1/2 beat de distancia.

    Parámetros:
        golpes: lista de golpes que quedaron del paso 2, ordenada por tiempo.
        beats: lista de tiempos de los beats.

    Devuelve:
        Lista de los golpes que quedan, ordenada por tiempo.
    """
    resultado = []

    for corrida in corridas(golpes, beats, 1/2):
        for i, golpe in enumerate(corrida):
            # busca los golpes 8.º (i = 7), 16.º (i = 15), 24.º (i = 23)...
            if (i + 1) % 8 != 0:
                resultado.append(golpe)

    return resultado

# PASO 4. Carriles.
TRADUCCIONES = {
    "dificil": [(0, 1, 2, 3, 4)],
    "medio": [(0, 1, 2, 3, 3), (0, 1, 2, 2, 3), (0, 1, 1, 2, 3), (0, 0, 1, 2, 3)],
    "facil": [(0, 1, 2, 2, 2), (0, 1, 1, 2, 2), (0, 1, 1, 1, 2),
              (0, 0, 1, 2, 2), (0, 0, 1, 1, 2), (0, 0, 0, 1, 2)],
}

def cambios_perdidos(golpes_experto: list, traduccion: tuple) -> int:
    """
    Cuenta cuántos cambios de carril del experto pierde una traducción.

    Un cambio de carril es un par de golpes consecutivos del experto cuyos
    carriles más bajos son distintos. La traducción pierde ese cambio si
    manda esos dos carriles al mismo carril nuevo.

    Parámetros:
        golpes_experto: todos los golpes del experto (tiempo, carriles, duracion),
                        ordenados por tiempo.
        traduccion: tupla de 5 enteros; la posición i indica a qué carril
                    nuevo va el carril i del experto.

    Devuelve:
        La cantidad de cambios de carril que se pierden con esa traducción.
    """
    bajos = [min(golpe[1]) for golpe in golpes_experto]
    perdidos = 0
    for i in range(1, len(bajos)):
        anterior = bajos[i - 1]
        actual = bajos[i]
        if anterior != actual and traduccion[anterior] == traduccion[actual]:
            perdidos += 1

    return perdidos


def elegir_traduccion(golpes_experto: list, dif_llegada: str) -> tuple:
    """
    Elige la traducción de carriles que se usa para toda la canción.

    Entre las traducciones candidatas de la dificultad, elige la que pierde
    menos cambios de carril del experto. Si varias empatan, devuelve la más
    grande, comparándolas número por número de izquierda a derecha.

    Parámetros:
        golpes_experto: todos los golpes del experto (tiempo, carriles, duracion),
                        ordenados por tiempo.
        dif_llegada: dificultad a generar ("dificil", "medio" o "facil").

    Devuelve:
        La traducción elegida: una tupla de 5 enteros, donde la posición i
        indica a qué carril nuevo va el carril i del experto.
    """
    trad_elegidas = []
    perdidos = len(golpes_experto)
    for traduccion in TRADUCCIONES[dif_llegada]:
        lost = cambios_perdidos(golpes_experto, traduccion)
        if lost < perdidos :
            perdidos = lost
            trad_elegidas = [traduccion]
        elif lost == perdidos:
            trad_elegidas.append(traduccion)

    return max(trad_elegidas)



def traducir_carriles(golpes: list, golpes_experto: list, traduccion: tuple) -> list:
    """
    Paso 4: aplica la traducción a los carriles de cada golpe.

    La traducción indica a qué carril va cada carril del experto, así que se
    aplica sobre los carriles que tiene el golpe en el experto, no sobre los
    que trae de la dificultad de arriba (que pueden estar ya traducidos).

    Parámetros:
        golpes: lista de golpes (tiempo, carriles, duracion) de esta dificultad.
        golpes_experto: todos los golpes del experto, de donde se toman los
                        carriles originales de cada golpe.
        traduccion: tupla de 5 enteros; la posición i indica a qué carril
                    nuevo va el carril i del experto.

    Devuelve:
        Lista de golpes con los carriles traducidos, sin repetidos y ordenados.
    """
    carriles_experto = {}
    for tiempo, carriles, _ in golpes_experto:
        carriles_experto[tiempo] = carriles

    golpes_traducidos = []
    for golpe in golpes:
        aux_golpe = []
        aux_golpe.append(golpe[0])
        aux_trastes = []
        for traste in carriles_experto[golpe[0]]:
            aux_trastes.append(traduccion[traste])
        aux_golpe.append(tuple(sorted(set(aux_trastes))))
        aux_golpe.append(golpe[2])

        golpes_traducidos.append(tuple(aux_golpe))

    return golpes_traducidos


# PASO 5. Acordes
def limitar_acordes(golpes: list, dif_llegada: str) -> list:
    """
    Paso 5: limita la cantidad de carriles de cada golpe.

    En fácil (máximo 1 carril) queda solo el carril más bajo. En medio y
    difícil (máximo 2 carriles) quedan el más bajo y el más alto. Se aplica
    sobre los carriles ya traducidos.

    Parámetros:
        golpes: lista de golpes (tiempo, carriles, duracion) ya traducidos.
        dif_llegada: dificultad a generar ("dificil", "medio" o "facil").

    Devuelve:
        Lista de golpes con los carriles limitados, ordenada por tiempo.
    """
    max_carriles = DIFICULTADES[dif_llegada]["max_carriles"]
    golpes_limitados = []

    for golpe in golpes:
        tiempo, carriles, duracion = golpe

        if max_carriles == 1 or len(carriles) == 1:
            nuevos_carriles = (min(carriles),)
        else:
            nuevos_carriles = (min(carriles), max(carriles))

        golpes_limitados.append((tiempo, nuevos_carriles, duracion))

    return golpes_limitados

# PASO 6. Notas largas.
def notas_largas(golpes: list, golpes_experto: list, beats: list, dif_llegada: str) -> list:
    """
    Paso 6: ajusta la duración de las notas largas.

    Para cada golpe, partiendo de su duración en el experto:
    1. Si hay un golpe siguiente, la duración no puede superar
       (tiempo del siguiente − su tiempo − H × d).
    2. Si la duración queda menor que d/4, pasa a ser 0 (nota corta).
    3. Se redondea a 3 decimales.

    Parámetros:
        golpes: lista de golpes (tiempo, carriles, duracion) de esta dificultad,
                ordenada por tiempo.
        golpes_experto: todos los golpes del experto, de donde se toma la
                        duración original de cada golpe.
        beats: lista de tiempos de los beats.
        dif_llegada: dificultad a generar ("dificil", "medio" o "facil").

    Devuelve:
        Lista de golpes con las duraciones ajustadas, ordenada por tiempo.
    """
    duraciones_experto = {}
    for tiempo, _, duracion in golpes_experto:
        duraciones_experto[tiempo] = duracion

    h = DIFICULTADES[dif_llegada]["H"]
    golpes_ajustados = []

    for i, golpe in enumerate(golpes):
        tiempo, carriles, _ = golpe
        duracion = duraciones_experto[tiempo]
        _, d = calc_beat_golpe(golpe, beats)

        # chequeo que haya siguiente para que no se rompa.
        if i + 1 < len(golpes):
            siguiente = golpes[i + 1][0]
            maxima = siguiente - tiempo - h * d
            if duracion > maxima:
                duracion = maxima

        if duracion < d / 4:
            duracion = 0.0

        duracion = round(duracion, 3)
        golpes_ajustados.append((tiempo, carriles, duracion))

    return golpes_ajustados
