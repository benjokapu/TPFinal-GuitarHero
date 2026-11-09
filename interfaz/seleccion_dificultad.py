'''
Pantalla donde el jugador seleccionara la dificultad de la cancion
'''

import os
import pygame
from interfaz.pantalla import Pantalla
from interfaz.funciones_provisorias import record
from interfaz.constantes import (COLOR_TEXTO, COLOR_RESALTADO,
                                 FONDO_OSCURO, LIENZO_ANCHO)

class SeleccionDificultad(Pantalla):
    '''
    Esta pantalla muestra los distintos niveles de dificultad por cancion
    '''
    def __init__(self, ruta):
        '''
        IN: ruta del .wav elegido en el menu
        '''
        self.ruta = ruta
        self.nombre = os.path.splitext(os.path.basename(ruta))[0]
        self.dificultades = ["facil", "medio", "dificil", "experto"]
        self.records = {}
        for dificultad in self.dificultades:
            # la cancion se guarda por el nombre del archivo
            self.records[dificultad] = record(os.path.basename(self.ruta), dificultad)
        self.indice = 0
        self.siguiente = None
        self.fuente = pygame.font.Font(None, 48)

    def dibujar(self, ventana):
        '''
        Rellenamos en ventana de un color, agregamos el nombre de la cancion
        como titulo y tambien dibujamos las dificultades establecidas con records 
        en cero (facil, medio, dificil y experto)
        IN:
            ventana: pygame.Surface. Superficie en donde dibujaremos.
        OUT:
            None
        '''
        ventana.fill(FONDO_OSCURO)
        mensaje = self.fuente.render(
            self.nombre, True, COLOR_TEXTO
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 80)))

        for i, dificultad in enumerate(self.dificultades):
            texto = f"{dificultad}   RÉCORD {self.records[dificultad]}"
            color = COLOR_RESALTADO if i == self.indice else COLOR_TEXTO
            mensaje_ = self.fuente.render(
                texto, True, color
            )
            ventana.blit(mensaje_, mensaje_.get_rect(center=(LIENZO_ANCHO//2, 220 + i * 60)))

