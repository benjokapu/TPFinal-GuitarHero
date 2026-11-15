'''
Pista en perspectiva: todo se proyecta hacia un punto de fuga
lo lejano se ve chico y arriba
lo cercano grande y abajo
'''
import pygame
from interfaz.constantes import (X_FUGA, Y_FUGA, Y_LINEA, PERSPECTIVA, ANCHO_CARRIL,
                                 TIEMPO_CAIDA, LIENZO_ANCHO, LIENZO_ALTO,
                                 COLOR_BORDE_PISTA)
# la pista va desde donde aparecen las notas (1) hasta un poco debajo
# de la linea de golpe para llegar al borde de abajo
FRACCION_LEJOS = 1
FRACCION_CERCA = -0.12

def proyectar(x_cerca: float, fraccion: float) -> tuple:
    '''
    IN:
        x_cerca: float, x del punto sobre la linea de golpe
        fraccion: float, 0 en la linea de golpe, 1 donde aparecen las notas
    OUT:
        tupla, (x, y, escala) en pantalla, escala 1 en la linea de golpe
    '''
    # la escala varia en funcion de la fraccion
    # a medida que es mas chica la fraccion, mas se va acercando a la linea de golpe
    # y mas se va pareciendo a la escala real = 1
    escala = 1 / (1 + PERSPECTIVA * fraccion)

    # en el parentesis sacamos distancia del punto al punto de fuga
    # multiplicamos por la escala para que achique esa distancia
    # sumamos la fuga para poder tener un resultado en el que poder dibujar
    x = X_FUGA + (x_cerca - X_FUGA) * escala
    # mismo en vertical
    y = Y_FUGA + (Y_LINEA - Y_FUGA) * escala
    return x, y, escala

def borde_carril(i: int, cantidad: int) -> float:
    '''
    obtener el borde izquierdo en pixeles de la coordenada x
    del carril sobre la linea de golpe del carril con indice i
    cada i suma un ANCHO_CARRIL

    IN:
        i: int, indice del carril
        cantidad: int, cantidad de carriles
    '''
    # (i - cantidad / 2) cuantos carriles nos corremos desde el centro
    # lo pasamos a pixeles con ANCHO_CARRIL
    # y le sumamos X_FUGA para centrar la pista
    return X_FUGA + (i - cantidad / 2) * ANCHO_CARRIL

def centro_carril(i: int, cantidad: int) -> float:
    '''
    x sobre la linea de golpe del centro del carril i
    es el borde izquierdo en x del carril mas medio carril

    IN:
        i: int, indice del carril
        cantidad: int, cantidad de carriles
    '''
    return borde_carril(i, cantidad) + ANCHO_CARRIL / 2

def dibujar_pista(ventana: pygame.Surface, cantidad: int, t: float, beats: list) -> None:
    '''
    Dibuja el fondo oscuro de la pista, trastes que bajan con
    cada beat, lineas entre carriles y bordes

    IN:
        ventana: pygame.Surface donde se dibuja
        cantidad: int, cantidad de carriles
        t: float, tiempo de la cancion en segundos
        beats: lista de floats, tiempos de los beats de la cancion
    '''
    izquierda = borde_carril(0, cantidad)
    derecha = borde_carril(cantidad, cantidad)
    
    # fondo con 4 esquinas proyectadas
    x1, y1, _ = proyectar(izquierda, FRACCION_LEJOS)
    x2, _, _ = proyectar(derecha, FRACCION_LEJOS)
    x3, y2, _ = proyectar(derecha, FRACCION_CERCA)
    x4, _, _ = proyectar(izquierda, FRACCION_CERCA)
    capa = pygame.Surface((LIENZO_ANCHO, LIENZO_ALTO))
    # necesitamos que solo se pegue el trapecio asi que lo negro de la capa
    # es lo que queda sin pintar
    capa.set_colorkey((0,0,0)) 
    # hacemos la figura un poco transparente
    capa.set_alpha(210)
    pygame.draw.polygon(capa, (10, 10, 30), [(x1, y1), (x2, y1), (x3, y2), (x4, y2)])
    ventana.blit(capa, (0, 0))

    # trastes: una linea por beat, bajan igual que las notas
    for beat in beats:
        # formula de notas, cada beat es como una nota del ancho de la pista
        fraccion = (beat - t) / TIEMPO_CAIDA
        # si esta entre 0 y 1 proyectamos los bordes con esa fraccion
        # y los unimos con una linea
        if 0 <= fraccion and fraccion <= FRACCION_LEJOS:
            xa, y, _ = proyectar(izquierda, fraccion)
            xb, _, _ = proyectar(derecha, fraccion)
            pygame.draw.line(ventana, (90, 90, 130), (xa, y), (xb, y), 2)

    # lineas entre carriles
    # inicia en 1 porque las lineas entre carriles son una menos que carriles
    # proyectar necesita 2 parametros por eso usamos indice 0 y 1 solamente
    # ultimo parametro indica grosor de .line
    for i in range(1, cantidad):
        x = borde_carril(i, cantidad)
        lejos = proyectar(x, FRACCION_LEJOS)
        cerca = proyectar(x, FRACCION_CERCA)
        pygame.draw.line(ventana, (70, 70, 110), (lejos[0], lejos[1]), (cerca[0], cerca[1]), 2)

    # dibujamos los bordes de la pista mas gruesos que los internos
    for x in (izquierda, derecha):
        lejos = proyectar(x, FRACCION_LEJOS)
        cerca = proyectar(x, FRACCION_CERCA)
        pygame.draw.line(ventana, COLOR_BORDE_PISTA, (lejos[0], lejos[1]), (cerca[0], cerca[1]), 5)

if __name__ == "__main__":
    # prueba visual abre una ventana con el fondo y la pista
    # moviendose sola con un beat cada medio segundo
    # se corre con: python -m interfaz.pista
    pygame.init()
    ventana = pygame.display.set_mode((LIENZO_ANCHO, LIENZO_ALTO))
    fondo = pygame.image.load("graficos/fondo_partida.png")
    fondo = pygame.transform.smoothscale(fondo, (LIENZO_ANCHO, LIENZO_ALTO))
    reloj = pygame.time.Clock()
    beats = [i * 0.5 for i in range(1000)]   # un beat cada medio segundo
    t = 0
    corriendo = True
    while corriendo:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
        t += reloj.tick(60) / 1000
        ventana.blit(fondo, (0, 0))
        dibujar_pista(ventana, 5, t, beats)
        pygame.display.flip()
    pygame.quit()