def validar_encabezado(linea, num_linea, encabezados):
    if ":" not in linea:
        raise ValueError(f"Linea {num_linea}: Encabezado sin ':'.")
    
    linea = linea[1:]
    encabezado, contenido = linea.split(":", 1)
    encabezado = encabezado.strip().lower()
    contenido = contenido.strip()

    if encabezado in encabezados:
        raise ValueError(f"Linea {num_linea}: Encabezado '{encabezado}' repetido.")
    if encabezado not in ("cancion", "beats"):
        raise ValueError(f"Linea {num_linea}: Encabezado '{encabezado}' invalido.")

    encabezados.append(encabezado)

    if contenido == "":
        raise ValueError(f"Linea {num_linea}: Encabezado '{encabezado}' vacio.")

    return encabezado, contenido

def validar_notas(Nota, num_linea):
    if len(Nota) != 2 and len(Nota) != 3:
        raise ValueError(f"Linea {num_linea}: La nota debe tener 2 o 3 valores.")
    
    tiempo = Nota[0]
    carril = Nota[1]
    duracion = Nota[2]

    try:
        float(tiempo)
        int(carril)
        float(duracion)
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
    beats = contenido.split()
    if len(beats) == 0:
        raise ValueError(f"Linea {num_linea}: No hay beats.")
    for beat in beats:
        try:
            float(beat)
        except ValueError:
            raise ValueError(f"Linea {num_linea}: Los beats deben ser numeros.")
        if beat < 0:
            raise ValueError(f"Linea {num_linea}: Los beats no deben ser negativos.")
        


def validar_nivl(ruta_archivo):
    encabezados = []
    notas = []
    tiempo_anterior = -1
    comenzaron_notas = False

    with open(ruta_archivo, "r") as nivel:
        num_linea = 0
        for linea in nivel:
            num_linea += 1
            linea = linea.strip()
            if linea[0] == "#":
                if comenzaron_notas:
                    raise ValueError(f"Linea {num_linea}: Hay un encabezado en una linea incorrecta.")
                
                encabezado, contenido = validar_encabezado(linea, num_linea, encabezados)
                if encabezado == "beats":
                    validar_beats(contenido, num_linea)

            else:
                comenzaron_notas = True
                Nota = linea.split()
                tiempo, carril, duracion = validar_notas(Nota, num_linea)

                if tiempo < tiempo_anterior:
                    raise ValueError(f"Linea {num_linea}: Las notas estan desordenadas.")
                tiempo_anterior = tiempo

                for nota_anterior in notas:
                    if tiempo == nota_anterior[0] and carril == nota_anterior[1]:
                        raise ValueError(f"Linea {num_linea}: Notas repetidas.")