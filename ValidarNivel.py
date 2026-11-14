def validar_encabezado(linea, num_linea, encabezados):
    if ":" not in linea:
        raise ValueError(f"Linea {num_linea}: Encabezado sin ':'.")
    
    encabezado, contenido = linea[1:].split(":", 1)
    encabezado = encabezado.strip().lower()
    contenido = contenido.strip()

    if encabezado in encabezados:
        raise ValueError(f"Linea {num_linea}: Encabezado '{encabezado}' repetido.")
    if encabezado not in ("cancion", "beats"):
        raise ValueError(f"Linea {num_linea}: Encabezado '{encabezado}' invalido.")
    if contenido == "":
        raise ValueError(f"Linea {num_linea}: Encabezado '{encabezado}' vacio.")
    
    encabezados[encabezado] = contenido

    return encabezado, contenido

def validar_notas(nota, num_linea):
    if len(nota) != 2 and len(nota) != 3:
        raise ValueError(f"Linea {num_linea}: La nota debe tener 2 o 3 valores.")
    
    tiempo = nota[0]
    carril = nota[1]
    duracion = 0
    if len(nota) == 3:
        duracion = nota[2]
    try:
        tiempo = float(tiempo)
        carril = int(carril)
        duracion = float(duracion)
    except ValueError:
        raise ValueError(f"Linea {num_linea}: Los valores deben ser numeros")

    if tiempo < 0:
        raise ValueError(f"Linea {num_linea}: El tiempo no debe ser negativo.")
    if carril not in (0,1,2,3,4):
        raise ValueError(f"Linea {num_linea}: El carril debe ser 0, 1, 2, 3 o 4.")
    if duracion < 0:
        raise ValueError(f"Linea {num_linea}: La duracion no debe ser negativa.")

    return tiempo, carril, duracion

def validar_beats(contenido, num_linea):
    beats = []
    for beat in contenido.split():
        try:
            beat = float(beat)
        except ValueError:
            raise ValueError(f"Linea {num_linea}: Los beats deben ser numeros.")
        
        if beat < 0:
            raise ValueError(f"Linea {num_linea}: Los beats no deben ser negativos.")
        if beat <= beats[-1]:
            raise ValueError(f"Linea {num_linea}: Los beats estan desordenados.")
        beats.append(beat)
    if len(beats) < 2:
        raise ValueError(f"Linea {num_linea}: La cancion no tiene beats suficientes.")

    return beats
        
def validar_nivl(ruta_archivo):
    encabezados = {}
    brats = []
    notas = []
    comenzaron_notas = False

    with open(ruta_archivo, "r", encoding="utf-8") as nivel:
        num_linea = 0
        for linea in nivel:
            num_linea += 1
            linea = linea.strip()
            if linea[0] == "#":
                if comenzaron_notas:
                    raise ValueError(f"Linea {num_linea}: Hay un encabezado en una linea incorrecta.")
                
                encabezado, contenido = validar_encabezado(linea, num_linea, encabezados)
                if encabezado not in ("cancion", "beats"):
                    raise ValueError(f"Linea {num_linea}: Hay un encabezado incorrecto ({encabezado})")
                if encabezado == "beats":
                    beats = validar_beats(contenido, num_linea)

            else:
                comenzaron_notas = True
                nota = linea.split()
                tiempo, carril, duracion = validar_notas(nota, num_linea)

                if notas != []:
                    if tiempo < notas[-1][0]:
                        raise ValueError(f"Linea {num_linea}: Las notas estan desordenadas.")
                    for nota_anterior in notas:
                        if carril == nota_anterior[1]:
                            if tiempo == nota_anterior[0]:
                                raise ValueError(f"Linea {num_linea}: Notas repetidas.")
                            if tiempo < round(nota_anterior[0] + nota_anterior[2], 3):
                                raise ValueError(f"Linea {num_linea}: Una nota empiza durante una nota larga del mismo carril.")

                notas.append((tiempo, carril, duracion))

    if notas == []:
        raise ValueError(f"El archivo no tiene notas")
    for clave in ("cancion", "beats"):
        if clave not in encabezados:
            raise ValueError(f"Linea {num_linea}: Falta el encabezado '{clave}'.")

    return encabezados["cancion"], beats, notas

if __name__ == "__main__":
    pass