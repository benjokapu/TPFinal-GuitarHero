'''
Pantalla que muestra un mensaje de error y vuelve al menu.
Es para que el juego nunca se cierre por un fallo
'''
import pygame
from interfaz.pantalla import Pantalla
from interfaz.constantes import (COLOR_TEXTO, FONDO_MENU, FUENTE,
                                 COLORES_CARRIL, LIENZO_ANCHO, LIENZO_ALTO)
from interfaz.fondos import cargar_fondo, dibujar_panel

class Error(Pantalla):
    '''
    Muestra el mensaje de una excepcion atrapada por otra pantalla
    '''
    def __init__(self, mensaje: str) -> None:
        '''
        IN:
            mensaje: str, el texto del error
        '''
        self.mensaje = mensaje
        self.siguiente = None
        self.fuente = pygame.font.Font(FUENTE, 36)

        # fondo del obelisco oscurecido para que se lea el texto
        self.fondo = cargar_fondo(FONDO_MENU, 110)

    def manejar_evento(self, evento:pygame.event.Event) -> None:
        '''
        Volver al menu si se presiona ENTER o ESCAPE

        IN:
            evento: pygame.event.Event. Evento de la tecla que el jugador presiono
        OUT:
            None
        '''
        if evento.type != pygame.KEYDOWN:
            return
        
        if evento.key in (pygame.K_RETURN, pygame.K_ESCAPE):
            # importamos en esta parte el menu porque las pantallas
            # que el Menu importa van a importar Error y viceversa
            from interfaz.menu import Menu
            self.siguiente = Menu() 

    def actualizar(self, dt: float) -> Pantalla | None:
        '''
        Actualizar la pantalla, nos quedamos en la actual o pasamos.
        dt debe estar porque siempre se llamara a actualizar con un argumento.

        IN: 
            dt: float, segundos desde el frame anterior (no se usa aca)
        OUT:
            objeto de tipo Pantalla para la pantalla siguiente o None
        '''
        return self.siguiente
    
    def dibujar(self, ventana: pygame.Surface) -> None:
        '''
        Dibujar error, el titulo, el mensaje y la indicacion sobre volver con Enter.

        IN:
            ventana: pygame.Surface, superficie donde se dibuja el frame
        OUT:
            None
        '''
        ventana.blit(self.fondo, (0, 0))

        # panel detras del mensaje de error
        panel = pygame.Rect(0, 0, 780, 440)
        panel.midtop = (LIENZO_ANCHO // 2, 150)
        dibujar_panel(ventana, panel)

        mensaje = self.fuente.render(
            "ERROR", True, COLORES_CARRIL[1]
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 200)))

        mensaje = self.fuente.render(
            self.mensaje, True, COLOR_TEXTO
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, LIENZO_ALTO//2)))

        mensaje = self.fuente.render(
            "Enter para volver al menú", True, COLOR_TEXTO
        )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 560)))
    