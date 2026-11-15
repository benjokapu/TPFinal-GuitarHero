"""
Loop principal del juego.
"""
import pygame
from interfaz.constantes import (LIENZO_ANCHO, LIENZO_ALTO, ESCALA, FPS)
from interfaz.menu import Menu

TAMANO_VENTANA = (LIENZO_ANCHO * ESCALA, LIENZO_ALTO * ESCALA)

def main() -> None:
    '''
    Arranca el juego, crea la ventana, lienzo, reloj y corre el bucle principal
    En cada frame mide tiempo, le paso los eventos a la pantalla actual, la
    atualiza, cambia de pantalla si es necesario y la dibuja
    Termina cuando se cierra la ventana

    IN:
        None
    OUT:
        None
    '''
    # inicializamos modulos de pygame
    pygame.init()
    # Superficie real que ve el jugador. Se crea una vez con set_mode
    ventana = pygame.display.set_mode(TAMANO_VENTANA)
    # Nombre que aparece
    pygame.display.set_caption("Guitar Hero")
    # Superficie auxiliar donde se dibuja cada frame
    lienzo = pygame.Surface((LIENZO_ANCHO, LIENZO_ALTO))
    
    # crear el reloj
    reloj = pygame.time.Clock()

    # Elegir primera pantalla
    actual = Menu()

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
    
