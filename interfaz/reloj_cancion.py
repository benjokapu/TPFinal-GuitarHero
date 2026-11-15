'''
Reloj de la cancion, mide en que segundo de la cancion estamos,
descontando las pausas e incluyendo la cuenta regresiva inicial
'''
import pygame
from interfaz.constantes import S_PREVIOS_CANCION

class RelojCancion:
    '''
    Cronometro con pausa basado en pygame.time.get_ticks()(ms actual desde
    que comenzo pygame.init())
    El tiempo arranca en -S_PREVIOS_CANCION (cuenta regresiva), llega a 0
    cuando debe empezar la musica y se congela mientras esta pausado
    '''
    def __init__(self) -> None:
        """
        Arranca el reloj en el momento de crearlo sin pausas

        IN:
            None
        OUT:
            None
        """
        self.inicio = pygame.time.get_ticks()
        self.tiempo_en_pausa = 0
        self.pausado_desde = None

    def pausar(self) -> None:
        '''
        Congela el tiempo de la cancion
        Si ya estaba pausado no hace nada

        IN: 
            None
        OUT:
            None
        '''
        if self.pausado_desde is None:
            self.pausado_desde = pygame.time.get_ticks()
        
    def reanudar(self) -> None:
        '''
        Sigue contando y descuenta lo que duro la pausa
        Si no estaba pausado, no hace nada
        IN:
            None
        OUT:
            None
        '''
        if self.pausado_desde is not None:
            pausa_actual = pygame.time.get_ticks() - self.pausado_desde
            self.tiempo_en_pausa += pausa_actual
            self.pausado_desde = None
        
    def tiempo(self) -> float:
        '''
        Devuelve el tiempo de la cancion

        IN:
            None
        OUT:
            float, en segundos, es negativo en la cuenta regresiva
            y no avanza mientras el reloj este pausado
        '''
        if self.pausado_desde is None:
            ahora = pygame.time.get_ticks()
        else:
            ahora = self.pausado_desde
        tiempo_cancion = (ahora - self.inicio - self.tiempo_en_pausa) / 1000 - S_PREVIOS_CANCION
        return tiempo_cancion
    

if __name__ == "__main__":
    '''
    Debe imprimir algo aproximado a -3, -2. -2, -1
    '''
    pygame.init()
    reloj = RelojCancion()
    print(reloj.tiempo())
    pygame.time.wait(1000)
    print(reloj.tiempo())
    reloj.pausar()
    pygame.time.wait(1000)
    print(reloj.tiempo())
    reloj.reanudar()
    pygame.time.wait(1000)
    print(reloj.tiempo())