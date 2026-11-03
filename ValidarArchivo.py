def validar_encabezado(linea, num_linea, encabezados):
    if ":" not in linea:
        raise ValueError(f"Linea {num_linea}: encabezado sin ':'.")
    
    linea = linea[1:]
    encabezado, contenido = linea.split(":", 1)
    encabezado = encabezado.strip().lower()
    contenido = contenido.strip()

    if encabezado in encabezados:
        raise ValueError(f"Linea {num_linea}: encabezado '{encabezado}' repetido")
    if encabezado not in ("cancion", "beats"):
        raise ValueError(f"Linea {num_linea}: encabezado '{encabezado}' invalido")

    encabezados.append(encabezado)

    if contenido == None:
        raise ValueError(f"Linea {num_linea}: encabezado '{encabezado}' vacio")

    return encabezado, contenido

