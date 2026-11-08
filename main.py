"""
Loop principal del juego.
"""
import pygame
from interfaz.constantes import (LIENZO_ANCHO, LIENZO_ALTO, ESCALA, FPS, FONDO_OSCURO)
from interfaz.pantalla import Pantalla

TAMANO_VENTANA = (LIENZO_ANCHO * ESCALA, LIENZO_ALTO * ESCALA)

class PantallaPrueba(Pantalla):
    '''
    Clase temporal para probar el loop principal.
    Objeto que decide que dibujar en el lienzo.
    '''
    def dibujar(self, ventana):
        '''
        Dibujar la pantalla completa con la superficie recibida.
        IN: 
            ventana: pygame.Surface, sobre lo que se dibuja el frame
        OUT:
            None
        '''
        ventana.fill(FONDO_OSCURO)

def main():
    # ventana minima
    pygame.init()
    # Superficie real que ve el jugador. Se crea una vez con set_mode
    ventana = pygame.display.set_mode(TAMANO_VENTANA)
    # Nombre que aparece
    pygame.display.set_caption("Prueba")
    # Superficie auxiliar donde se dibuja cada frame
    lienzo = pygame.Surface((LIENZO_ANCHO, LIENZO_ALTO))
    
    # crear el reloj
    reloj = pygame.time.Clock()

    # Elegir primera pantalla
    actual = PantallaPrueba()

    # Loop principal. Solo delega
    corriendo = True
    while corriendo:
        # MEDIR TIEMPO
        dt = reloj.tick(FPS) / 1000

        # EVENTOS
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            else:
                actual.manejar_evento(evento)
        
        # ACTUALIZAR PANTALLA
        siguiente = actual.actualizar(dt)
        if siguiente is not None:
            # cambio de pantalla
            actual = siguiente
        # DIBUJAR
        actual.dibujar(lienzo)     
        # pasar lienzo a la ventana
        copia = pygame.transform.scale(lienzo, TAMANO_VENTANA)                                   
        ventana.blit(copia, (0, 0))
        # MOSTRAR
        pygame.display.flip()            
    
    pygame.quit()


if __name__ == "__main__":
    main()
    
