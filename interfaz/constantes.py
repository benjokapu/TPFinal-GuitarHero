'''
Constantes compartidas a traves de toda la interfaz 
y usadas en varios archivos.
'''
import pygame

LIENZO_ANCHO, LIENZO_ALTO = 960, 720
ESCALA = 1
FPS = 60
FONDO_OSCURO = (0, 0, 0)
COLORES_CARRIL = [
    (57, 255, 20),   # verde neon
    (255, 49, 49),   # rojo neon
    (255, 240, 31),  # amarillo neon
    (0, 170, 255),   # azul electrico
    (255, 140, 0),   # naranja neon
]
COLOR_TEXTO = (233, 224, 210)
COLOR_RESALTADO = (57, 255, 20)
S_PREVIOS_CANCION = 3

TIEMPO_CAIDA = 1.5   # segundos que tarda una nota en bajar
RADIO_NOTA = 25

Y_LINEA = 600        # altura de la linea de golpe
ANCHO_CARRIL = 80    # ancho de carril en pixeles
CARPETA_CHARTS = "charts"

# tecla de cada carril
TECLAS_CARRIL = [pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f, pygame.K_g]

CARRILES_POR_DIFICULTAD = {"facil": 3, "medio": 4, "dificil": 5, "experto": 5}

# textos que aparecen sobre el carril al juzgarlo
TEXTOS_RESULTADOS = {
    "perfecto": ("¡PERFECTO!", (57, 255, 20)),
    "bien": ("BIEN", (255, 240, 31)),
    "fallada": ("Fallada", (255, 140, 0)),
    "nota falsa": ("FALSA", (255, 140, 0)),
}
DURACION_TEXTO = 0.5   # segundos que tarda en desvanecerse