''' 
Clase base de todas las pantallas: 
Cada pantalla hereda de Pantalla y redefine solo
los metodos que necesita.
'''
import pygame     # para los typehints
class Pantalla:
    '''
    Contrato comun a todas las pantallas del juego.
    Se llama a estos tres metodos sobre la pantalla
    actual en cada frame, sin saber la pantalla especifica.
    Los metodos aca tienen un comportamiento por defecto que no
    hace nada.
    '''
    def manejar_evento(self, evento: pygame.event.Event) -> None:
        ''' Reacciona a un evento de pygame.
        Las pantallas reaccionan a la entrada del jugador.
        Por defecto se ignora el evento.
        
        IN:
            evento: pygame.event.Event, que ocurrio en este frame
        OUT:
            None'''
        pass

    def actualizar(self, dt: float) -> 'Pantalla | None':
        '''Actualiza el estado de la pantalla y decide si hay que cambiarla.
        
        IN: 
            dt: float, diferencia de tiempo entre el frame anterior y el actual en seg.
        OUT:
            La pantalla a la que hay que pasar o None para quedarse en esta.
        ''' 
        return None
    
    def dibujar(self, ventana: pygame.Surface) -> None:
        '''Dibuja la pantalla completa sobre la superficie recibida.
        Por defecto no dibuja nada.
        
        IN: 
            ventana: pygame.Surface, sobre la que se dibuja el frame
        OUT:
            None
        '''
        pass
