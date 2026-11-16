'''
Generar la biblioteca de canciones agrupadas por genero
y aquellas que no tienen genero en 'Sin Género'. Si no
hubiera ninguna sin genero, esa opcion no estaria disponible
'''
import os
from interfaz.constantes import CARPETA_CHARTS

def es_wav(ruta: str) -> bool:
    '''
    Recibe una ruta y determina si es o no una cancion
    
    IN:
        ruta: str, ruta que queremos determinar si es o no cancion
    
    OUT:
        bool, si es_archivo y cancion o no
    '''
    es_archivo = os.path.isfile(ruta)
    es_cancion = ruta.lower().endswith(".wav")
    return es_archivo and es_cancion

def leer_canciones(carpeta_canciones: str='canciones') -> dict:
    '''
    Devuelve un diccionario de generos, con una lista de canciones
    dentro de cada genero. Si hay canciones que no tienen genero, 
    se las agrega al ultimo elemento 'Sin Género'
    IN:
        carpeta_canciones: ruta de la carpeta de canciones
    
    OUT:   
        generos: dict. Devuelve el diccionario con
        generos en orden como elementos, y dentro de cada uno 
        una lista con las canciones. 'Sin Género' como último
        elemento si es que hay canciones que no tengan genero
    '''
    generos = {}
    canciones_sueltas = []
    # si dos canciones comparten el mismo nombre nos quedamos solo con la primera
    nombres_vistos = []
    elementos_carpeta = os.listdir(carpeta_canciones)

    for elemento in sorted(elementos_carpeta, key=str.lower):
        ruta = os.path.join(carpeta_canciones, elemento)
        
        es_directorio = os.path.isdir(ruta)
        if es_directorio:            
                
            canciones_genero = []
            elementos_genero = os.listdir(ruta)
            
            for posible_cancion in sorted(elementos_genero, key=str.lower):   
                ruta_posible_cancion = os.path.join(ruta, posible_cancion)
                if es_wav(ruta_posible_cancion) and posible_cancion not in nombres_vistos:
                    canciones_genero.append(ruta_posible_cancion)
                    nombres_vistos.append(posible_cancion)
            if canciones_genero:
                generos[elemento] = canciones_genero

        elif es_wav(ruta) and elemento not in nombres_vistos:
            canciones_sueltas.append(ruta)
            nombres_vistos.append(elemento)
    if canciones_sueltas:
        generos["Sin Género"] = canciones_sueltas
    
    return generos

def ruta_chart(ruta_cancion: str) -> str:
    '''
    Devuelve donde esta o donde se guarda el chart de una cancion
    el mismo nombre con .txt, en la carpeta de charts

    IN:
        ruta_cancion: str, ruta del .wav
    OUT:
        str, ruta del .txt
    '''
    nombre = os.path.splitext(os.path.basename(ruta_cancion))[0]
    return os.path.join(CARPETA_CHARTS, nombre + ".txt")
    
if __name__ == "__main__":
    resultado = leer_canciones("prueba_canciones")
    assert list(resultado.keys()) == ["Metal", "Rock", "Sin Género"], "clave u orden incorrectos"
    assert resultado["Rock"] == [
        os.path.join("prueba_canciones", "Rock", "abba.wav"),
        os.path.join("prueba_canciones", "Rock", "believer.wav"),
    ], "canciones de Rock incorrectas o desordenadas"
    assert resultado["Sin Género"] == [
        os.path.join("prueba_canciones", "Hitman.wav"),
    ], "canciones sueltas incorrectas"