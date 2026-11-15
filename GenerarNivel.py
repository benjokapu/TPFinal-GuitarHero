import os
import autochart

def ordenar_y_eliminar_repetidas(notas_red):
    """
    Convierte las notas de la red al formato (tiempo, carril, duracion): redondea el
    tiempo a 3 decimales, separa los acordes en una tupla por carril y elimina las
    notas repetidas (mismo tiempo y mismo carril), conservando la mayor duracion.
    Devuelve las notas ordenadas por tiempo y, a igual tiempo, por carril.

    Entrada:
        notas_red: Una lista de objetos Nota de autochart (con tiempo, trastes y duracion)
    Salida:
        notas: Una lista de tuplas (tiempo, carril, duracion), ordenada y sin repetidas
    """
    notas_filtradas = {}
    for nota in notas_red:
        tiempo = round(nota.tiempo, 3)
        trastes = nota.trastes
        duracion = nota.duracion
        for carril in trastes:
            clave = (tiempo, carril)
            if clave in notas_filtradas:
                notas_filtradas[clave] = max(duracion, notas_filtradas[clave])
            else:
                notas_filtradas[clave] = duracion

    notas = [(tiempo, carril, duracion) for (tiempo, carril), duracion in notas_filtradas.items()]
    notas.sort()

    return notas

def recortar_notas(notas):
    """
    Recorta las notas largas para que terminen al menos 0.05 s antes de la siguiente
    nota de su mismo carril. Despues, toda nota con duracion menor a 0.1 s pasa a ser
    corta (duracion 0), y las duraciones se redondean a 3 decimales.

    Entrada:
        notas: Una lista de tuplas (tiempo, carril, duracion), ordenada por tiempo
    Salida:
        notas_recortadas: Una lista de tuplas (tiempo, carril, duracion) con las
        duraciones ya recortadas
    """
    notas_recortadas= []
    for i, nota in enumerate(notas):
        tiempo, carril, duracion = nota
        if duracion > 0:
            for s in range(i + 1, len(notas)):
                siguiente_nota = notas[s]
                if siguiente_nota[1] == carril:
                    margen = siguiente_nota[0] - 0.05
                    if tiempo + duracion > margen:
                        duracion = round(margen - tiempo, 3)
                    break
        if duracion < 0.1:
            duracion = 0
        notas_recortadas.append((tiempo, carril, round(duracion, 3)))

    return notas_recortadas

def filtrar_notas(notas_red):
    """
    Esta funcion llama a las 2 funciones necesarias para aplicar todos los filtros necesarios a todas las notas
    de una cancion. 

    Entrada:
        notas_red: Una lista de tuplas que contiene la informacion de cada una de las notas de la cancion
    Salida:
        notas: Una lista de tuplas con todas las notas filtradas de una cancion
    """
    notas = ordenar_y_eliminar_repetidas(notas_red)
    notas = recortar_notas(notas)
    
    return notas

def obtener_beats(beats):
    """
    Convierte los beats de la cancion a un texto, con cada tiempo escritp con
    exactamente 3 decimales y separados por un espacio.

    Entrada:
        beats: Una tupla o lista con los tiempos de los beats, en segundos
    Salida:
        beats_texto: El texto con todos los beats, listo para escribir en el archivo de nivel
    """
    beats_texto = ""
    for beat in beats:
        beats_texto += f"{beat:.3f} "
    beats_texto = beats_texto.strip() 

    return beats_texto

def guardar_nivel(ruta_guardado, ruta_cancion, beats, notas):
    """
    Crea el archivo de nivel con el formato de la consigna: los encabezados
    (cancion y beats) y despues una linea por nota. Si el archivo ya existe,
    lanza FileExistsError y no lo pisa.

    Entrada:
        ruta_guardado: La ruta del archivo de nivel a crear (por ejemplo: charts/believer.txt)
        ruta_cancion: La ruta del wav de la cancion, en el encabezado se guarda solo su nombre
        beats: Los beats de la cancion, tal como los devuelve la red
        notas: Una lista de tuplas (tiempo, carril, duracion) ya filtradas
    """
    beats_texto = obtener_beats(beats)
    with open(f"{ruta_guardado}", "x", encoding="utf-8") as nivel:
        nivel.write(f"# cancion: {os.path.basename(ruta_cancion)}\n")
        nivel.write(f"# beats: {beats_texto}")
        for tiempo, carril, duracion in notas: #Puse el \n al principio porque la consigna pedia que no quedaran lineas vacias, y si ponia el \n al final me quedaba una fila vacia
            if duracion > 0:
                nivel.write(f"\n{tiempo:.3f} {carril} {duracion:.3f}")
            else:
                nivel.write(f"\n{tiempo:.3f} {carril}")

def generar_nivel(ruta_cancion, ruta_guardado, avance=None):
    """
    Genera el nivel experto de una cancion y lo guarda en un archivo de nivel.
    Si el archivo ya existe, no hace nada. Si no existe, usa la red autochart y
    guarda las notas ya filtradas.

    Las excepciones de la red (por ejemplo, FileNotFoundError si el wav no existe)
    y las que lance la funcion de progreso (para cancelar) no se atrapan aca: las
    maneja quien llama a esta funcion.

    Entrada:
        ruta_cancion: La ruta del wav de la cancion
        ruta_guardado: La ruta donde se guarda el archivo de nivel
        progreso:Una funcion f(fraccion, texto) a la que la red llama mientras trabaja, para informar el avance
    """
    try:
        with open(ruta_guardado, "r") as nivel:
            return
    except FileNotFoundError:
        pass
    if avance is None:
        cancion_red = autochart.generar(ruta_cancion)
    else:
        cancion_red = autochart.generar(ruta_cancion, progreso=avance)

    notas = filtrar_notas(cancion_red.notas["experto"])
    guardar_nivel(ruta_guardado, ruta_cancion, cancion_red.beats, notas)