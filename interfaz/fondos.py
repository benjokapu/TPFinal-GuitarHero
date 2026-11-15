'''
Carga de las imagenes de fondo de las pantallas
'''
import pygame
from interfaz.constantes import LIENZO_ANCHO, LIENZO_ALTO, COLOR_BORDE_PISTA

def cargar_fondo(ruta: str, oscuridad: int=0) -> pygame.Surface:
    '''
    Carga una imagen y la escala al tamaño del lienzo. Si oscuridad es
    mayor a 0 le pega encima un negro semitransparente para que se lea mejor el texto

    IN: 
        ruta: str, ruta de la imagen
        oscuridad: int de 0 a 255, cuanto se oscurece
    OUT:
        pygame.Surface del tamaño del lienzo
    '''
    imagen = pygame.image.load(ruta)
    # smoothscale suaviza al achicar para que no quede pixelado
    imagen = pygame.transform.smoothscale(imagen, (LIENZO_ANCHO, LIENZO_ALTO))
    # lo mismo que en pausa un negro con alpha arriba de todo
    sombra = pygame.Surface((LIENZO_ANCHO, LIENZO_ALTO))
    sombra.set_alpha(oscuridad)
    imagen.blit(sombra, (0, 0))
    return imagen

def dibujar_panel(ventana: pygame.Surface, rect: pygame.Rect) -> None:
    '''
    Dibuja un panel oscuro semitransparente con borde celeste redondeado

    IN:
        ventana: pygame.Surface donde se dibuja
        rect: pygame.Rect, posicion y tamaño del panel
    OUT:
        None
    '''
    # el negro de la capa no se ve por colorkey
    # y lo que pintamos queda semitransparente (alpha)
    capa = pygame.Surface(rect.size)
    capa.set_colorkey((0, 0, 0))
    capa.set_alpha(190)
    pygame.draw.rect(capa, (12, 12, 32), capa.get_rect(), border_radius=14)
    ventana.blit(capa, rect.topleft)
    # borde celeste encima, opaco
    pygame.draw.rect(ventana, COLOR_BORDE_PISTA, rect, 2, border_radius=14)