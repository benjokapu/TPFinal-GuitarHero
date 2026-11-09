'''
Definicion de clase del Menu de juego
'''
import os
import pygame
from interfaz.pantalla import Pantalla
from interfaz.biblioteca import leer_canciones
from interfaz.constantes import (COLOR_TEXTO, COLOR_RESALTADO,
                                 FONDO_OSCURO, LIENZO_ANCHO,
                                 LIENZO_ALTO)
from interfaz.seleccion_dificultad import SeleccionDificultad

class Menu(Pantalla):
    '''
    Menu del juego, muestra las canciones de las carpetas agrupadas por 
    enero y permite recorrerlas con las flechas y elegir una. Hereda todos
    los metodos de la clase padre Pantalla.
    '''
    def __init__(self, carpeta="canciones"):
        try:
            self.generos = leer_canciones(carpeta)
        except FileNotFoundError:
            # sin carpeta, el menu muestra el mensaje de que 
            # no hay canciones en vez de cerrarse
            self.generos = {} 
        self.nombres_generos = list(self.generos.keys())
        self.indice_genero = 0
        self.indice_cancion = 0
        self.siguiente = None
        self.fuente = pygame.font.Font(None, 48) # Fuente por defecto de pygame

    def manejar_evento(self, evento:pygame.event) -> None:
        '''
        Manejamos los eventos recibidos cuando se presiona una tecla
        Nos interesa saber si la tecla presionada es igual a ciertas
        de pygame para planificar como vamos a variar los colores segun
        el indice de cancion en el que estemos colocados
        IN:
            evento: pygame.Event, una tecla presionada por el jugador
        OUT:
            None
        '''
        if evento.type != pygame.KEYDOWN or not self.nombres_generos:
            return
        
        genero = self.nombres_generos[self.indice_genero]
        canciones = self.generos[genero]

        # Usamos in para que el jugador elija moverse con las flechitas
        # o con las letas w, s, a, d
        # El modulo lo usamos porque x ejemplo si estamos parados en la
        # cancion de indice 0, si vamos para arriba con las teclas tenemos
        # que restarle uno al indice, pero estariamos en el indice -1 y si nos
        # seguimos moviendo en esa direccion vamos a generar problemas y no se va
        # a ver como que siempre tenemos una opcion marcada. Con el modulo
        # vamos a quedar siempre en el indice contrario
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
    
    def actualizar(self, dt):
        '''
        Mantenemos constanto el self.siguiente. Por ahora no hacemos nada.
        IN:
            dt: segundos de diferencia entre el frame pasado y el actual
        OUT:
            self.siguiente: el siguiente estado, que va a ser el mismo que
            tenemos declarado segun como funciona actualmente el codigo
        '''
        return self.siguiente

    def dibujar(self, ventana:pygame.Surface) -> None:
        '''
        Rellenamos en ventana de un color, agregamos el titulo del juego, el genero
        de cancion y las canciones disponibles dentro del genero.
        IN:
            ventana: pygame.Surface. Superficie en donde dibujaremos.
        OUT:
            None
        '''
        # RELLENAMOS VENTANA
        ventana.fill(FONDO_OSCURO)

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
        mensaje = self.fuente.render(
            f"{genero}", True, COLOR_TEXTO
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 180)))

        # CANCIONES
        rutas = self.generos[genero]
        for i, ruta in enumerate(rutas):
            # Obtenemos el nombre del archivo
            archivo = os.path.splitext(os.path.basename(ruta))[0]
            color = COLOR_RESALTADO if i == self.indice_cancion else COLOR_TEXTO
            mensaje = self.fuente.render(
                archivo, True, color
            )
            ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 260 + i * 50 )))
