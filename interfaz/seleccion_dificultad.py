'''
Pantalla donde el jugador seleccionara la dificultad de la cancion
'''

import os
import pygame
from interfaz.pantalla import Pantalla
from Puntajes import obtener_record
from interfaz.constantes import (COLOR_TEXTO, COLOR_RESALTADO,
                                LIENZO_ANCHO, FONDO_MENU, FUENTE, NOMBRES_DIFICULTAD)
from interfaz.error import Error
from interfaz.partida import Partida
from interfaz.biblioteca import ruta_chart
from interfaz.generacion import Generacion
from interfaz.fondos import cargar_fondo, dibujar_panel

class SeleccionDificultad(Pantalla):
    '''
    Esta pantalla muestra los distintos niveles de dificultad por cancion
    '''
    def __init__(self, ruta: str) -> None:
        '''
        IN: 
            ruta: str, ruta del .wav elegido en el menu
        OUT: 
            None
        '''
        self.ruta = ruta
        self.nombre = os.path.splitext(os.path.basename(ruta))[0]
        self.dificultades = ["facil", "medio", "dificil", "experto"]
        self.records = {}
        for dificultad in self.dificultades:
            # la cancion se guarda por el nombre del archivo
            self.records[dificultad] = obtener_record(os.path.basename(self.ruta), dificultad)
        self.indice = 0
        self.siguiente = None
        self.fuente = pygame.font.Font(FUENTE, 40)

        # fondo del obelisco oscurecido para que se lea el texto
        self.fondo = cargar_fondo(FONDO_MENU, 110)

    def manejar_evento(self, evento:pygame.event.Event) -> None:
        '''
        Movernos a traves de la lista de dificultades segun lo que presiona
        el jugador.
        Enter genera o juega, Escape vuelve, desplazamiento hacia arriba con flechas, 
        y con W/S
        IN:
            evento: pygame.event, evento de pulsar o no pulsar teclas
        OUT:
            None
        '''
        if evento.type != pygame.KEYDOWN:
            return
        
        if evento.key in (pygame.K_DOWN, pygame.K_s):
            self.indice = (self.indice + 1) % len(self.dificultades)
        elif evento.key in (pygame.K_UP, pygame.K_w):
            self.indice = (self.indice - 1) % len(self.dificultades)
        
        elif evento.key == pygame.K_RETURN:
            dificultad = self.dificultades[self.indice]
            # sin chart antes hay que generar con la red
            if not os.path.exists(ruta_chart(self.ruta)):
                self.siguiente = Generacion(self.ruta, dificultad)
            else:
                # si el chart o el audio fallan mostramos error y no se cierra juego
                try:
                   self.siguiente = Partida(self.ruta, dificultad)
                except Exception as e:
                    self.siguiente = Error(str(e))
        elif evento.key == pygame.K_ESCAPE:
            # lo importamos aca para evitar el import circular con menu.py y que tire ImportError
            from interfaz.menu import Menu
            self.siguiente = Menu()

    def actualizar(self, dt: float) -> Pantalla | None:
        '''
        Mantenemos constante el self.siguiente.
        IN:
            dt: float, segundos de diferencia entre el frame pasado y el actual
        OUT:
            self.siguiente: Pantalla, el siguiente estado o None para quedarnos
        '''
        return self.siguiente

    def dibujar(self, ventana: pygame.Surface) -> None:
        '''
        Pegamos el fondo, agregamos el nombre de la cancion
        como titulo y tambien dibujamos las dificultades establecidas con records 
        en cero (facil, medio, dificil y experto)
        IN:
            ventana: pygame.Surface. Superficie en donde dibujaremos.
        OUT:
            None
        '''
        ventana.blit(self.fondo, (0, 0))

        # panel detras de las dificultades
        panel = pygame.Rect(0, 0, 600, 280)
        panel.midtop = (LIENZO_ANCHO // 2, 180)
        dibujar_panel(ventana, panel)

        mensaje = self.fuente.render(
            self.nombre, True, COLOR_TEXTO
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 80)))

        # dos columnas con el nombre alineado a la izquierda y el record a la derecha
        izquierda = panel.left + 50
        derecha = panel.right - 50
        for i, dificultad in enumerate(self.dificultades):
            color = COLOR_RESALTADO if i == self.indice else COLOR_TEXTO
            y = 220 + i * 60

            nombre = self.fuente.render(NOMBRES_DIFICULTAD[dificultad], True, color)
            ventana.blit(nombre, nombre.get_rect(midleft=(izquierda, y)))

            record = self.fuente.render(f"RÉCORD {self.records[dificultad]}", True, color)
            ventana.blit(record, record.get_rect(midright=(derecha, y)))