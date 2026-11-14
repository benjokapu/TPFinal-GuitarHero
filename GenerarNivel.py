import os
import autochart

def ordenar_y_eliminar_repetidas(salida_red):
    notas = []
    for nota in salida_red:
        tiempo = round(nota.tiempo, 3)
        trastes = nota.trastes
        duracion = nota.duracion
        for carril in trastes:
            repetida = False
            for i, anterior_nota in enumerate(notas):
                if tiempo == anterior_nota[0] and carril == anterior_nota[1]:
                    repetida = True
                    if duracion > anterior_nota[2]:
                        notas[i] = (tiempo, carril, duracion)
                    break
            if not repetida:
                notas.append((tiempo, carril, duracion))
    notas.sort()

    return notas

def recortar_notas(notas):
    notas_recortadas= []
    for i, nota in enumerate(notas):
        tiempo, carril, duracion = nota
        if duracion > 0:
            for s in range(i + 1, len(notas)):
                siguiente_nota = notas[s]
                if siguiente_nota[1] == carril:
                    margen = siguiente_nota[0] - 0.05
                    if tiempo + duracion > margen:
                        duracion = margen - tiempo
                    break
        if duracion < 0.1:
            duracion = 0
        notas_recortadas.append((tiempo, carril, round(duracion, 3)))

    return notas_recortadas

def filtrar_notas(notas_red):
    notas = ordenar_y_eliminar_repetidas(notas_red)
    notas = recortar_notas(notas)
    
    return notas

def obtener_beats(beats):
    beats_texto = ""
    for beat in beats:
        beats_texto += f"{beat:.3f} "
    beats_texto = beats_texto.strip() 

    return beats_texto

def guardar_nivel(ruta_guardado, ruta_cancion, beats, notas):
    os.makedirs("charts", exist_ok=True)
    
    beats_texto = obtener_beats(beats)
    with open(f"{ruta_guardado}", "x", encoding="utf-8") as nivel:
        nivel.write(f"# cancion: {ruta_cancion.strip(".wav")}\n")
        nivel.write(f"# beats: {beats_texto}")
        for tiempo, carril, duracion in notas: #Puse el \n al principio porque la consigna pedia que no quedaran lineas vacias, y si ponia el \n al final me quedaba una fila vacia
            if duracion > 0:
                nivel.write(f"\n{tiempo:.3f} {carril} {duracion:.3f}")
            else:
                nivel.write(f"\n{tiempo:.3f} {carril}")

def generar_nivel(ruta_cancion, ruta_guardado):
    try:
        with open(ruta_guardado, "r") as nivel:
            return
    except FileNotFoundError:
        pass

    cancion_red = autochart.generar(ruta_cancion)
    notas = filtrar_notas(cancion_red.notas["experto"])
    guardar_nivel(ruta_guardado, ruta_cancion, cancion_red.beats, notas)

if __name__ == "__main__":
    pass