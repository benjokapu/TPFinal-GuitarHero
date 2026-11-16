'''
Constantes compartidas a traves de toda la interfaz 
y usadas en varios archivos.
'''
import pygame

LIENZO_ANCHO, LIENZO_ALTO = 960, 720
ESCALA = 1
FPS = 60
FONDO_OSCURO = (0, 0, 0)
FONDO_MENU = "graficos/imagen_obelisco.png"
COLORES_CARRIL = [
    (57, 255, 20),   # verde neon
    (255, 49, 49),   # rojo neon
    (255, 240, 31),  # amarillo neon
    (0, 170, 255),   # azul electrico
    (255, 140, 0),   # naranja neon
]
COLOR_TEXTO = (233, 224, 210)
COLOR_RESALTADO = (40, 170, 255)   # celeste intenso
S_PREVIOS_CANCION = 3

TIEMPO_CAIDA = 1.5   # segundos que tarda una nota en bajar
RADIO_NOTA = 24

Y_LINEA = 600        # altura de la linea de golpe
ANCHO_CARRIL = 80    # ancho de carril en pixeles
CARPETA_CHARTS = "charts"

# tecla de cada carril
TECLAS_CARRIL = [pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f, pygame.K_g]

CARRILES_POR_DIFICULTAD = {"facil": 3, "medio": 4, "dificil": 5, "experto": 5}
NOMBRES_DIFICULTAD = {"facil": "Fácil", "medio": "Medio", "dificil": "Difícil", "experto": "Experto"}

# textos que aparecen sobre el carril al juzgarlo
TEXTOS_RESULTADOS = {
    "perfecto": ("¡PERFECTO!", (110, 255, 200)),
    "bien": ("BIEN", (255, 240, 31)),
    "fallada": ("FALLADA", (255, 49, 49)),
    "nota falsa": ("FALSA", (255, 140, 0)),
    "cortada": ("CORTADA", (170, 170, 180))
}
DURACION_TEXTO = 0.5   # segundos que tarda en desvanecerse

# constantes de perspectiva
# las lineas de la pista se juntan en el punto de fuga
X_FUGA = LIENZO_ANCHO//2              # x donde se juntan las lineas si siguieran
Y_FUGA = 250                          # y donde se juntan las lineas si siguieran
PERSPECTIVA = 3                       # que tanto se achica lo lejano
COLOR_BORDE_PISTA = (116, 172, 223)   # celeste

FONDO_PARTIDA = "graficos/fondo_partida.png"

FUENTE = "graficos/NewRocker-Regular.ttf"      # opcion 2: Rye-Regular.ttf