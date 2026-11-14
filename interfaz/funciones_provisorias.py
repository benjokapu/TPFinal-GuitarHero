'''
Funciones provisorias para poder desarrollar la interfaz mientras los
demás terminan la lógica del juego. Tienen los mismos nombres y
parámetros que las reales; cuando estén, se borra este archivo y se
cambian los imports.
'''


def record(cancion, dificultad):
    '''
    Provisoria (parte 1): siempre devuelve 0.

    IN:
        cancion: str, nombre del archivo de la canción (ej. "Hitman.wav").
        dificultad: str, "facil", "medio", "dificil" o "experto".
    OUT:
        int, el récord de esa canción en esa dificultad.
    '''
    return 0


class MotorProvisorio:
    '''
    Provisorio (parte 3): tiene los mismos atributos y métodos que el
    motor real, pero no juzga nada.
    '''

    def __init__(self, notas):
        self.puntaje = 0
        self.combo = 0
        self.multiplicador = 1
        self.energia = 50
        self.eventos = []          # resultados recientes: (resultado, carril)

    def apretar(self, carril, t):
        '''Se apretó la tecla del carril en el tiempo t de la canción.'''
        pass

    def soltar(self, carril, t):
        '''Se soltó la tecla del carril en el tiempo t de la canción.'''
        pass

    def actualizar(self, t):
        '''Avanza al tiempo t: el real detecta acá las notas falladas.'''
        pass

    def perdio(self):
        '''True si la energía llegó a 0.'''
        return False

    def termino(self):
        '''True si ya no quedan notas por juzgar y terminó la canción.'''
        return False