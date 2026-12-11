'''
Definicion de clase del Menu de juego
'''
import os
import pygame
from interfaz.pantalla import Pantalla
from interfaz.biblioteca import leer_canciones
from interfaz.constantes import (COLOR_TEXTO, COLOR_RESALTADO, COLOR_BORDE_PISTA,
                                 LIENZO_ANCHO, LIENZO_ALTO, FONDO_MENU, FUENTE)
from interfaz.seleccion_dificultad import SeleccionDificultad
from interfaz.fondos import cargar_fondo, dibujar_panel

# cantidad maxima de canciones que se muestran a la vez en el panel
CANCIONES_VISIBLES = 4

class Menu(Pantalla):
    '''
    Menu del juego, muestra las canciones de las carpetas agrupadas por 
    genero y permite recorrerlas con las flechas y elegir una
    '''
    def __init__(self, carpeta: str="canciones") -> None:
        '''
        IN: 
            carpeta: str, ruta de la carpeta
        OUT:
            None
        '''
        try:
            self.generos = leer_canciones(carpeta)
        except FileNotFoundError:
            # sin carpeta, el menu muestra el mensaje de que 
            # no hay canciones en vez de cerrarse
            self.generos = {} 
        self.nombres_generos = list(self.generos.keys())
        self.indice_genero = 0
        self.indice_cancion = 0
        self.inicio = 0
        self.siguiente = None
        self.fuente = pygame.font.Font(FUENTE, 40)
        # fondo del obelisco oscurecido para que se lea el texto
        self.fondo = cargar_fondo(FONDO_MENU, 110)

    def manejar_evento(self, evento:pygame.event.Event) -> None:
        '''
        Con las flechas o W/A/S/D cambia de cancion y de genero
        con Enter el jugador eliga cancion y pasa a seleccion de dificultad
        IN:
            evento: pygame.Event, una tecla presionada por el jugador
        OUT:
            None
        '''
        if evento.type != pygame.KEYDOWN or not self.nombres_generos:
            return
        
        genero = self.nombres_generos[self.indice_genero]
        canciones = self.generos[genero]

        # usamos in para que jugadr pueda moverse con flechas o W/S/A/D
        # % hace que al pasarse de un extremo se vuelva al otro
        if evento.key in (pygame.K_DOWN, pygame.K_s):
            self.indice_cancion = (self.indice_cancion + 1) % len(canciones)
        elif evento.key in (pygame.K_UP, pygame.K_w):
            self.indice_cancion = (self.indice_cancion - 1) % len(canciones)
        elif evento.key in (pygame.K_RIGHT, pygame.K_d):
            self.indice_genero = (self.indice_genero + 1) % len(self.generos)
            self.indice_cancion = 0
        elif evento.key in (pygame.K_LEFT, pygame.K_a):
            self.indice_genero = (self.indice_genero - 1) % len(self.generos)
            self.indice_cancion = 0
        elif evento.key == pygame.K_RETURN:
            self.siguiente = SeleccionDificultad(canciones[self.indice_cancion])
    
    def actualizar(self, dt: float) -> Pantalla | None:
        '''
        IN:
            dt: float, segundos de diferencia entre el frame pasado y el actual
        OUT:
            la Pantalla SeleccionDificultad si se apreto Enter o None para quedarse
        '''
        return self.siguiente

    def dibujar(self, ventana:pygame.Surface) -> None:
        '''
        Pegamos fondo, titulo del juego, genero elegido y canciones del genero

        IN:
            ventana: pygame.Surface. Superficie en donde dibujaremos.
        OUT:
            None
        '''
        # FONDO
        ventana.blit(self.fondo, (0, 0))

        # TITULO
        mensaje = self.fuente.render(
            "GUITAR HERO", True, COLOR_TEXTO
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 80)))
        if not self.generos:
            mensaje = self.fuente.render(
                "No hay canciones", True, COLOR_TEXTO
            )
            ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, LIENZO_ALTO//2)))
            return
        
        # GENERO
        genero = self.nombres_generos[self.indice_genero]
        rutas = self.generos[genero]

        if self.indice_cancion < self.inicio:
            self.inicio = self.indice_cancion
        elif self.indice_cancion >= self.inicio + CANCIONES_VISIBLES:
            self.inicio = self.indice_cancion - CANCIONES_VISIBLES + 1
        visibles = rutas[self.inicio:self.inicio + CANCIONES_VISIBLES]


        # panel detras del genero y las canciones, abajo del obelisco
        # su alto crece con la cantidad de canciones del genero
        panel = pygame.Rect(0, 0, 560, 100 + len(visibles) * 50)
        panel.midtop = (LIENZO_ANCHO // 2, 400)
        dibujar_panel(ventana, panel)

        # el genero entre flechitas y en celeste para que se note
        # que se puede cambiar con izquierda y derecha
        mensaje = self.fuente.render(
            f"< {genero} >", True, COLOR_BORDE_PISTA
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 440)))

        # CANCIONES
        for i, ruta in enumerate(visibles):
            indice_real = self.inicio + i

            # barra detras de la cancion elegida para que se note mas
            # va antes del texto para que no lo tape
            if indice_real == self.indice_cancion:
                barra = pygame.Rect(0, 0, 520, 44)
                barra.center = (LIENZO_ANCHO // 2, 500 + i * 50)
                pygame.draw.rect(ventana, (40, 60, 90), barra, border_radius=10)

            # Obtenemos el nombre del archivo
            archivo = os.path.splitext(os.path.basename(ruta))[0]
            color = COLOR_RESALTADO if indice_real == self.indice_cancion else COLOR_TEXTO
            mensaje = self.fuente.render(
                archivo, True, color
            )
            ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 500 + i * 50)))