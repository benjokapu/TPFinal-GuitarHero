'''
Pantalla de pausa, congela la partida y permite continuar o volver al menu'''
import pygame
from interfaz.pantalla import Pantalla
from interfaz.constantes import (FONDO_OSCURO, COLOR_TEXTO, COLOR_RESALTADO,
                                 LIENZO_ANCHO, LIENZO_ALTO)

class Pausa(Pantalla):
    '''
    Muestra la partida congelada de fondo medio oscurecida, con las opciones
    de continuar o volver al menu. Recibe la partida en curso y al continuar
    devuelve esa misma partida para no perder su estadp
    '''
    def __init__(self, partida):
        '''
        IN:
            partida: Partida, la partida en curso pausada
        '''
        self.partida = partida
        self.opciones = ["Continuar", "Volver al menú"]
        self.indice = 0
        self.siguiente = None
        self.fuente = pygame.font.Font(None, 48)
    
    def continuar(self):
        '''
        Reanuda la partida y vuelve a la misma
        '''
        self.partida.reanudar()
        self.siguiente = self.partida

    def manejar_evento(self, evento):
        '''
        Con las flechas o W/S cambia la opcion elegida
        con Return la ejecuta y con Escape continua la partida
        
        IN:
            evento: pygame.event.Event, evento del frame
        '''
        if evento.type != pygame.KEYDOWN:
            return
        
        if evento.key in (pygame.K_s, pygame.K_DOWN):
            self.indice = (self.indice + 1) % len(self.opciones)
        elif evento.key in (pygame.K_w, pygame.K_UP):
            self.indice = (self.indice - 1) % len(self.opciones)
        elif evento.key == pygame.K_ESCAPE:
            self.continuar()
        elif evento.key == pygame.K_RETURN:
            if self.indice == 0:
                self.continuar()
            else:
                pygame.mixer.music.stop()
                # importamos de manera local para evitar que se importe menu.py de manera circular
                from interfaz.menu import Menu
                self.siguiente = Menu()

    def actualizar(self, dt):
        '''
        IN:
            dt: float, segundos desde el frame anterior (no lo usamos)
        OUT:
            La partida actual si se continua, el menu si se sale o None para quedarnos en pausa
        '''
        return self.siguiente
    
    def dibujar(self, ventana):
        '''
        Dibuja la partida congelada, un overlay oscuro semitransparente
        encima y las opciones de pausa

        INÑ
            ventana: pygame.Surface, superficie donde vamos a dibujar el frame
        
        :param self: Descripción
        :param ventana: Descripción
        '''
        # dibujar partida de fondo congelada porque el reloj esta pausado
        self.partida.dibujar(ventana)

        # overlay oscuro, con alpha 170 de 255 vemos el juego a un tercio de brillo
        overlay = pygame.Surface((LIENZO_ANCHO, LIENZO_ALTO))
        overlay.set_alpha(170)
        overlay.fill(FONDO_OSCURO)
        ventana.blit(overlay, (0,0))

        # convertimos el texto en una imagen Surface ypegamos la imagen en la ventana
        titulo = self.fuente.render("PAUSA", True, COLOR_TEXTO)
        ventana.blit(titulo, titulo.get_rect(center=(LIENZO_ANCHO//2, 220)))

        # si el indice es igual al que eligio el jugador pintamos de color resaltado
        for i, opcion in enumerate(self.opciones):
            color = COLOR_RESALTADO if i == self.indice else COLOR_TEXTO
            texto = self.fuente.render(opcion, True, color)
            ventana.blit(texto, texto.get_rect(center=(LIENZO_ANCHO//2, 340 + i * 60)))