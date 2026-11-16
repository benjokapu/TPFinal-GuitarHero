"""
Generación en cascada de las dificultades difícil, medio y fácil.

Encadena los seis pasos definidos en niveles.dificultades.
"""

from ValidarNivel import cargar_validar_nivl
from niveles.golpes import generar_golpes
from niveles.dificultades import (
    separacion_minima,
    corridas_alternadas,
    respiro,
    elegir_traduccion,
    traducir_carriles,
    limitar_acordes,
    notas_largas,
)


def generar_dificultad(golpes: list, golpes_experto: list, beats: list, dif_llegada: str) -> list:
    """
    Aplica los seis pasos para generar una dificultad a partir de la de arriba.

    Pasos: separación mínima, corridas alternadas, respiro (solo en difícil),
    traducción de carriles, límite de acordes y notas largas.

    Parámetros:
        golpes: golpes de la dificultad de arriba (experto para difícil,
                difícil para medio, medio para fácil).
        golpes_experto: todos los golpes del experto, para elegir la
                        traducción y tomar las duraciones originales.
        beats: lista de tiempos de los beats.
        dif_llegada: dificultad a generar ("dificil", "medio" o "facil").

    Devuelve:
        Lista de golpes de la dificultad generada, ordenada por tiempo.
    """
    golpes = separacion_minima(golpes, beats, dif_llegada)
    golpes = corridas_alternadas(golpes, beats, dif_llegada)

    if dif_llegada == "dificil":
        golpes = respiro(golpes, beats)

    traduccion = elegir_traduccion(golpes_experto, dif_llegada)
    golpes = traducir_carriles(golpes, golpes_experto, traduccion)
    golpes = limitar_acordes(golpes, dif_llegada)
    golpes = notas_largas(golpes, golpes_experto, beats, dif_llegada)

    return golpes


def generar_dificultades(golpes_experto: list, beats: list) -> dict:
    """
    Genera las tres dificultades en cascada: difícil desde experto,
    medio desde difícil y fácil desde medio.

    Parámetros:
        golpes_experto: todos los golpes del experto.
        beats: lista de tiempos de los beats.

    Devuelve:
        Diccionario con las claves "dificil", "medio" y "facil", y como
        valor la lista de golpes de cada dificultad.
    """
    dificil = generar_dificultad(golpes_experto, golpes_experto, beats, "dificil")
    medio = generar_dificultad(dificil, golpes_experto, beats, "medio")
    facil = generar_dificultad(medio, golpes_experto, beats, "facil")

    return {"dificil": dificil, "medio": medio, "facil": facil}


if __name__ == "__main__":
    _, beats, notas = cargar_validar_nivl("charts_ejemplo/ejemplo_consigna.txt")
    golpes_experto = generar_golpes(notas)

    # devuelve un diccionario.
    dificultades = generar_dificultades(golpes_experto, beats)

    print(f"Golpes de experto: {len(golpes_experto)}")
    for nombre, golpes in dificultades.items():
        print(f"{nombre}: {len(golpes)} golpes")

