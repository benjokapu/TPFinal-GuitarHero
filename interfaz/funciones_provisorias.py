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
    motor real, pero no juzga nada. Termina 1.5 s después de la última nota.
    '''

    def __init__(self, notas):
        self.puntaje = 0
        self.combo = 0
        self.multiplicador = 1
        self.energia = 50
        self.eventos = []
        self.fin = notas[-1][0] + 1.5 if notas else 0
        self.t = 0

    def apretar(self, carril, t):
        # prueba
        self.eventos.append(("perfecto", carril))
        

    def soltar(self, carril, t):
        pass

    def actualizar(self, t):
        self.t = t

    def perdio(self):
        return False

    def termino(self):
        return self.t > self.fin

    def estadisticas(self):
        '''Con las mismas claves que el estado del motor de la parte 3.'''
        return {"puntaje": self.puntaje, "perfectos": 0, "bien": 0,
                "falladas": 0, "falsas": 0, "combo_max": 0,
                "largas_completadas": 0, "largas_total": 0,
                "precision": 0.0, "estrellas": 1}