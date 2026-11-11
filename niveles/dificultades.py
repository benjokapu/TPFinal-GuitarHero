"""
Generación de las dificultades difícil, medio y fácil a partir de los golpes.

Implementa los pasos de la consigna: separación mínima, corridas alternadas
y respiro.
"""

from niveles.golpes import dar_notas, generar_golpes, calc_beat_golpe, calc_importancia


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
    importa = []
    for golpe in golpes:
        importa.append(calc_importancia(golpe, beats))

    importancias = []
    for impor, golpe in zip(importa, golpes):
        importancias.append((impor, golpe))

    importancias.sort()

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



if __name__ == "__main__":
    notas, beats = dar_notas("charts_ejemplo/ejemplo_experto.txt")
    golpes = generar_golpes(notas)

    paso1 = separacion_minima(golpes, beats, "dificil")
    paso2 = corridas_alternadas(paso1, beats, "dificil")
    paso3 = respiro(paso2, beats)

    print(f"Golpes de experto: {len(golpes)}")
    print(f"Después del paso 1: {len(paso1)}")
    print(f"Después del paso 2: {len(paso2)}")
    print(f"Después del paso 3: {len(paso3)}")