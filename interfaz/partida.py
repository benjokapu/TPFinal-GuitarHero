import os
import pygame
from interfaz.pantalla import Pantalla
from dificultades import dar_notas
from interfaz.constantes import CARPETA_CHARTS, FONDO_OSCURO, COLORES_CARRIL
from interfaz.reloj_cancion import RelojCancion


class Partida(Pantalla):
    def __init__(self, ruta, dificultad):
        self.ruta = ruta
        self.dificultad = dificultad
        cancion_extension = os.path.basename(self.ruta)
        nombre_cancion = os.path.splitext(cancion_extension)[0]
        ruta_chart = os.path.join(CARPETA_CHARTS, nombre_cancion + ".txt")
        self.notas = dar_notas(ruta_chart)
        self.cantidad_carriles = 5
        pygame.mixer.music.load(self.ruta)
        self.musica_empezo = False
        self.siguiente = None
        self.fuente = pygame.font.Font(None, 48)
        self.reloj = RelojCancion()

    def actualizar(self, dt):
        t = self.reloj.tiempo()
        if t >=0 and not self.musica_empezo:
            pygame.mixer.music.play()
            self.musica_empezo = True
        return self.siguiente
    
    def dibujar(self, ventana):
        ventana.fill(FONDO_OSCURO)
        # La tupla contiene (x borde izquierdo, y de arriba, ancho de carril, alto: hasta donde llega el golpe)
        pygame.draw.rect(ventana, COLORES_CARRIL[0], (280, 0, 80, 600), 2)

    def proyectar(self, x_cerca, p):
        #calcular escala
        #calcular x e y
        #devolver x,y,escala
        pass