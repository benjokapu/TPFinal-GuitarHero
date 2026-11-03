import autochart

def ordenar_y_eliminar_repetidas(salida_red):
    notas = []
    for nota in salida_red:
        tiempo = round(nota.tiempo, 3)
        trastes = nota.trastes
        duracion = round(nota.duracion, 3)
        for carril in trastes:
            nota_filtrada = (tiempo, carril, duracion)
            repetida = False
            for i, anterior_nota in enumerate(notas):
                if tiempo == anterior_nota[0] and carril == anterior_nota[1]:
                    repetida = True
                    if duracion < anterior_nota[2]:
                        nota_filtrada = notas[i]
                    break
            if not repetida:
                notas.append(nota_filtrada)
    notas.sort()

    return notas

def recortar_notas(notas):
    notas_recortadas= []
    for i, nota in enumerate(notas):
        tiempo, carril, duracion = nota
        if duracion > 0.1:
            for s in range(i + 1, len(notas)):
                siguiente_nota = notas[s]
                if siguiente_nota[1] == carril:
                    margen = siguiente_nota[0] - 0.05
                    if tiempo + duracion > margen:
                        duracion = margen - tiempo
                    break
        else:
            duracion = 0
        notas_recortadas.append((tiempo, carril, round(duracion, 3)))

    return notas_recortadas

def filtrar_notas(notas_red):
    notas = ordenar_y_eliminar_repetidas(notas_red)
    notas = recortar_notas(notas)
    return notas

def obtener_beats(beats_red):
    beats = ""
    for beat in beats_red:
        beats += f"{beat}\n"
    
    return beats

def guardar_nivel(ruta_guardado, ruta_cancion, beats, notas):
    with open(f"{ruta_guardado}", "x") as nivel:
        nivel.write(f"# cancion: {ruta_cancion}\n")
        nivel.write(f"# beats: {beats}")
        for tiempo, carril, duracion in notas: #Puse el \n al principio porque la consigna pedia que no quedaran lineas vacias, y si ponia el \n al final me quedaba una fila vacia
            if duracion > 0:
                nivel.write(f"\n{tiempo} {carril} {duracion}")
            else:
                nivel.write(f"\n{tiempo} {carril}")

def generar_nivel(ruta_cancion, ruta_guardado):
    cancion_red = autochart.generar(ruta_cancion)
    notas = filtrar_notas(cancion_red.notas["experto"])
    beats = obtener_beats(cancion_red.beats)
    guardar_nivel(ruta_guardado, ruta_cancion, beats, notas)

    return notas

if __name__ == "__main__":
    notas = generar_nivel("ACDC - T.N.T..wav", "charts/ACDC - T.N.T..txt")
    print(notas[:20])