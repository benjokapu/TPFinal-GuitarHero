'''
Pantalla de generacion, crea con la red neuronal el nivel de una cancion
que todavia no tiene chart, y despues arranca la partida'''
import os
import pygame
from interfaz.pantalla import Pantalla
from interfaz.biblioteca import ruta_chart
from interfaz.partida import Partida
from interfaz.error import Error
from GenerarNivel import generar_nivel
from interfaz.constantes import (COLOR_TEXTO, LIENZO_ANCHO, FONDO_MENU, FUENTE)
from interfaz.fondos import cargar_fondo, dibujar_panel

class Generacion(Pantalla):
    '''
    Genera con la red neuronal el nivel de una cancion sin chart
    muestra un cartel, llama a la red en el frame siguiente y pasa a la partida
    o a la pantalla de error si falla algo
    '''
    def __init__(self, ruta, dificultad):
        '''
        IN:
            ruta: str, ruta del .wav de la cancion sin chart
            dificultad: str, la dificultad que eligio el jugador
        '''
        self.ruta = ruta
        self.dificultad = dificultad
        self.nombre = os.path.splitext(os.path.basename(ruta))[0]
        self.siguiente = None
        self.fuente = pygame.font.Font(FUENTE, 40)
        # la red congela el bucle, mostramos el cartel y recien en el
        # proximo frame genera
        self.mostrado = False
        
        # fondo del obelisco oscurecido para que se lea el texto
        self.fondo = cargar_fondo(FONDO_MENU, 110)


    def actualizar(self, dt):
        '''
        En el primer frame no hace nada y cambia la bandera para dibujar el cartel
        En el segundo genera el nivel y pasa a la partida o pantalla de error si falla

        IN:
            dt: float, segundos desde el frame anterior (no lo usamos)
        OUT:
            la partida, pantalla de error o None para quedarse
        '''
        if not self.mostrado:
            self.mostrado = True
            return None

        try:
            generar_nivel(self.ruta, ruta_chart(self.ruta))
            return Partida(self.ruta, self.dificultad)
        except Exception as e:
            return Error(str(e))
        
    def dibujar(self, ventana):
        '''
        Muestra el cartel de generacion. Se dibuja en el primer frame
        despues el juego queda quieto con este cartel mientras la red genera

        IN:
            ventana: pygame.Surface, supericie donde dibuja
        '''
        ventana.blit(self.fondo, (0, 0))

        # panel detras de los textos de generacion
        panel = pygame.Rect(0, 0, 640, 260)
        panel.midtop = (LIENZO_ANCHO // 2, 230)
        dibujar_panel(ventana, panel)

        # lista de tuplas con (texto, altura)
        lineas = [
            ("Generando el nivel...", 280),
            (self.nombre, 360),
            ("Puede tardar unos minutos", 440),
        ]
        for texto, y in lineas:
            mensaje = self.fuente.render(
                texto, True, COLOR_TEXTO
                )
            ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, y)))