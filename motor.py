Puntos = {"perfecto": 100, "bien": 50, "fallada": 0, "nota falsa": 0}
Energia = {"perfecto": 2, "bien": 1, "fallada": -6, "nota falsa": -3}
Contadores = {"perfecto": "perfectos", "bien": "bien", "fallada": "falladas", "nota falsa": "falsas"}

def crear_estado(notas):
    '''
    Arma el estado inicial de la partida a partir de las notas de la canción

    Entra:
        notas: lista de tuplas (tiempo, carril, duracion)
    Sale:
        Un diccionario con las notas dentro de una lista convertidas a diccionarios, a las que se les agrega
        "resultado" (None si todavía no fue juzgada) y "sosteniendo" (True si la
        nota larga se está manteniendo apretada), y aparte puntaje, combo,
        energía y contadores en su valor inicial
    '''
    lista = []
    for tiempo, carril, duracion in notas:
        lista.append({"tiempo": tiempo, "carril": carril, "duracion": duracion, "resultado": None, "sosteniendo" : False})
    largas = 0
    for nota in lista:
        if nota['duracion'] > 0:
            largas += 1
    return {
        "notas": lista,
        "puntaje": 0,
        "combo": 0,
        "combo_max": 0,
        "energia": 50,
        "perfectos": 0,
        "bien": 0,
        "falladas": 0,
        "falsas": 0,
        "largas_completadas": 0,
        "largas_total": largas,
        "perdio": False
    }

def buscar_nota(estado, carril, t):
    '''
    Busca, en el carril que fue apretado, la nota que todavia no fue juzgada y que
    esta mas cerca del momento en que se apreto

    Entra:
        estado: diccionario, devuelto por crear_estados
        carril: int, carril que apreto el jugador
        t: float, segundo de la cancion en que apreto
    Sale:
        dict, si la nota encontrada, o None si no queda ninguna en ese carril
    '''
    
    mejor = None
    mejor_dif = None
    for nota in estado["notas"]:
        if nota["carril"] == carril and nota["resultado"] is None:
            dif = abs(t - nota["tiempo"])
            if mejor is None or dif < mejor_dif:
                mejor = nota
                mejor_dif = dif
    return mejor

def juzgar(segundos):

    '''
    Clasifica los golpes segun que tan lejos estuvo de la nota, cuanto mas cerca mejor.. 

    Entra:
        segundos: float, distancia en segundos entre el golpe y la nota
    Sale:
        str, "perfecto" (hasta 0.050 s), "bien" (hasta 0.100 s) o "nota falsa"
    '''

    if segundos <= 0.050:
        return "perfecto"
    elif segundos <= 0.100:
        return "bien"
    else:
        return "nota falsa"


def multiplicador(combo):
    '''
    Calcula el multiplicador de puntaje segun el combo

    Entra:
        combo: int, cantidad de aciertos seguidos
    Sale:
        int, de 1 a 4 (sube exactamente 1 cada 10 aciertos)
    '''    
    return min(4, 1 + combo // 10)


def aplicar_resultado(estado, resultado):
    '''
    Aplica un resultado al estado (recordemos que es un diccionario): actualiza el puntaje, combo, energia y
    si corresponde combo max. Si la energia llega a 0, marca que perdio

    Entra:
        estado: dict, el estado de la partida (se modifica)
        resultado: str, "perfecto", "bien", "fallada" o "nota falsa"
    Sale:
        None
    '''

    if resultado == "perfecto" or resultado == "bien":
        estado["puntaje"] += Puntos[resultado] * multiplicador(estado["combo"])
        estado["combo"] += 1
        if estado["combo"] > estado["combo_max"]:
            estado["combo_max"] = estado["combo"]
    else:
        estado["combo"] = 0
    estado["energia"] += Energia[resultado]
    estado["energia"] = max(0, min(100, estado["energia"]))
    estado[Contadores[resultado]] += 1
    if estado["energia"] == 0:
        estado["perdio"] = True


def apretar(estado, carril, t):
    '''
    Resuelve que pasa cuando el jugador aprieta un carril.
    - Si no hay ninguna nota sin juzgar en ese carril q se apreto, es una "nota falsa".
    - Si el golpe fue "perfecto" o "bien", la nota queda marcada con ese
      resultado (y si es larga, empieza a sostenerse).
    - Si el golpe quedo demasiado lejos, es una "nota falsa" y igualmente la nota no se
      marca, asi que se puede acertar despues.
    En todos los casos se aplica el resultado al estado (puntos, combo y energia).

    Entra:
        estado: dict, el estado de la partida (se modifica)
        carril: int, carril apretado
        t: float, tiempo de la cancion en que se apreto
    Sale:
        str, "perfecto", "bien" o "nota falsa"
    '''
    nota = buscar_nota(estado, carril, t)
    if nota is None:
        aplicar_resultado(estado, 'nota falsa')
        return 'nota falsa'
    diferencia = abs(nota['tiempo'] - t)
    resultado = juzgar(diferencia)
    if resultado == "perfecto" or resultado == "bien":
        nota['resultado'] = resultado
        if nota['duracion'] > 0:
            nota['sosteniendo'] = True
    aplicar_resultado(estado, resultado)
    return resultado

def calcular_estrellas(precision):
    '''
    Convierte la precision de la partida en una cantidad de estrellas

    Entra:
        precision: float, entre 0 y 1
    Sale:
        int, de 1 a 5 (5 desde 0.95, 4 desde 0.85, 3 desde 0.70 y
        2 desde 0.50; con menos de 0.50 son 1)
        
    '''
    if precision >= 0.95:
         return 5
    elif precision >= 0.85:
         return 4
    elif precision >= 0.7:
              return 3
    elif precision >= 0.5:
              return 2
    else:
         return 1

def buscar_sostenida(estado, carril):
    '''
    Devuelve la nota larga que el jugador esta manteniendo apretada en un
    carril, es decir, la que esta marcada con sosteniendo en True.
    Sirve para saber, al soltar una tecla, que nota larga estaba tocando.

    Entra:
        estado: dict, el estado de la partida
        carril: int, carril donde se quiere buscar
    Sale:
        dict, la nota larga sostenida en ese carril, o None si no hay
        ninguna sostenida ahi
    '''
    for nota in estado["notas"]:
        if nota['carril'] == carril and nota['sosteniendo'] == True:
            return nota
    return None


def soltar(estado, carril, t):
    '''
    Resuelve que pasa cuando el jugador suelta la tecla de un carril.
    - Si en ese carril no habia una nota larga sostenida, no hace nada.
    - Si la habia, deja de estar sostenida. Si se solto a 0.100 s o menos
      del final de la nota (o despues), la nota se completa. Si se solto
      antes, queda cortada: no va a sumar energia, pero tampoco pierde el combo.

    Entra:
        estado: dict, el estado de la partida (se modifica)
        carril: int, carril de la tecla que se solto
        t: float, segundo de la cancion en que se solto
    Sale:
        None
    '''
    nota = buscar_sostenida(estado, carril)
    if nota is None:
        return None
    nota['sosteniendo'] = False
    fin = nota['duracion'] + nota['tiempo']
    if t >= fin - 0.1:
        completar_larga(estado, nota)
        return None
    return "cortada"

def completar_larga(estado, nota):
    '''
    Marca una nota larga como completada: la nota deja de estar sostenida,
    se suman 2 puntos de energia y se cuenta una nota
    larga completada mas.

    Entra:
        estado: dict, el estado de la partida (se modifica)
        nota: dict, la nota larga que se completo (se modifica)
    Sale:
        None
    '''
    nota['sosteniendo'] = False
    estado["energia"] = min(100, estado["energia"] + 2)
    estado["largas_completadas"] += 1


class Motor:
    '''
        Crea el motor de una partida: arma el estado inicial con las notas,
        deja vacia la lista de eventos, pone el reloj interno en 0 y
        sincroniza los atributos que lee la pantalla.

        Entra:
            notas: lista de tuplas (tiempo, carril, duracion)
        Sale:
            None
        '''
    def __init__(self, notas):
        self.estado = crear_estado(notas)
        self.eventos = []
        self.t = 0
        self.sincronizar()

    def perdio(self):
        '''
        Informa si el jugador perdio la partida, es decir, si se quedo sin
        energia.
        '''
        return self.estado['perdio']

    def apretar(self, carril, t):
        '''
        Procesa que el jugador apreto un carril: juzga el golpe, anota el
        resultado y el carril en la lista eventos (para mostrarlo en
        pantalla) y actualiza los atributos que lee la pantalla.

        Entra:
            carril: int, carril que apreto el jugador
            t: float, segundo de la cancion en que lo apreto
        Sale:
            None
        '''
        resultado = apretar(self.estado, carril, t)
        self.eventos.append((resultado, carril))
        self.sincronizar()

    def actualizar(self, t):
        '''
        Se llama en cada frame del juego para poner al dia el motor con el
        segundo actual de la cancion. Hace estos pasos, en orden:

        1. Calcula dt: los segundos que pasaron desde la ultima vez que se
           la llamo, y guarda t como nuevo ultimo instante.
        2. Revisa todas las notas. Para cada una:
           a. Si es una nota larga que el jugador esta sosteniendo: le suma
              puntos al puntaje (100 por segundo, por el multiplicador, por
              dt). Si ya llego al final de la nota, la da por completada,
              aunque el jugador siga apretando.
           b. Si todavia no fue juzgada y ya pasaron mas de 0.100 s de su
              momento, la marca como "fallada": le baja la energia al
              jugador, le corta el combo y anota la fallada en eventos para
              que la pantalla muestre el cartel.
        3. Actualiza los atributos que lee la pantalla (puntaje, combo,
           energia y multiplicador).

        Entra:
            t: float, segundo actual de la cancion
        Sale:
            None
        '''
        dt = t - self.t
        self.t = t
        for nota in self.estado["notas"]:
            if nota['sosteniendo']:
                self.estado["puntaje"] += (100*multiplicador(self.estado["combo"])*dt)
                fin =  nota['duracion'] + nota['tiempo']
                if self.t >= fin:
                    completar_larga(self.estado, nota)
            if nota['resultado'] == None and t >nota['tiempo'] + 0.1:
                nota["resultado"] = 'fallada'
                aplicar_resultado(self.estado, 'fallada')
                self.eventos.append(('fallada', nota["carril"]))
        self.sincronizar()

    def sincronizar(self):
        '''
        Copia el puntaje, el combo, la energia y el multiplicador del
        diccionario self.estado a atributos del motor (self.puntaje,
        self.combo, etc.).

        Finalidad: la pantalla lee esos valores como atributos
        (self.motor.puntaje), no como diccionario. Hay que llamarla cada vez
        que algo cambia para que la pantalla muestre siempre los valores
        actuales. El puntaje se redondea a entero.

        Sale:
            None
        '''
        self.puntaje = round(self.estado["puntaje"])
        self.combo = self.estado["combo"]
        self.energia = self.estado["energia"]
        self.multiplicador = multiplicador(self.estado["combo"]) 

    def termino(self):
        '''
        Informa si la partida termino. Termina cuando se cumplen las tres
        cosas a la vez:
        1. todas las notas ya fueron juzgadas (acertadas o falladas),
        2. ninguna nota larga se esta sosteniendo,
        3. pasaron 1.5 segundos desde que termino la ultima nota.
        La pantalla la consulta en cada frame para pasar a los resultados.

        Sale:
            bool, True si la partida termino y False si todavia sigue
        '''
        for nota in self.estado["notas"]:
            if nota['resultado'] == None or nota['sosteniendo'] == True:
                return False
        ultima = self.estado['notas'][-1]['tiempo']
        if self.t > ultima + nota['duracion'] + 1.5:
            return True
        return False

    def estadisticas(self):
        '''
        Arma el resumen de la partida, para mostrarlo en la pantalla de
        resultados y guardar el record.

        La precision se calcula como (perfectos + 0.5 * bien) / total de
        notas: un perfecto vale uno, un "bien" vale la mitad y las falladas
        y falsas no suman. Si la cancion no tiene notas, la precision es 0.

        Sale:
            dict con las claves puntaje (entero), perfectos, bien, falladas,
            falsas, combo_max, largas_completadas, largas_total, precision
            (entre 0 y 1) y estrellas (de 1 a 5)
        '''
        total = len(self.estado["notas"])
        if total == 0:
            precision = 0.0
        else:
            precision = (self.estado["perfectos"] + 0.5 * self.estado["bien"]) / total
        return {
                "puntaje": round(self.estado["puntaje"]),
                "perfectos": self.estado["perfectos"],
                "bien": self.estado["bien"],
                "falladas": self.estado["falladas"],
                "falsas": self.estado["falsas"],
                "combo_max": self.estado["combo_max"],
                "largas_completadas": self.estado["largas_completadas"],
                "largas_total": self.estado["largas_total"],
                "precision": precision,
                "estrellas": calcular_estrellas(precision),
                    }

    def soltar(self, carril, t):
        '''
        Procesa que el jugador solto la tecla de un carril: le avisa a la
        funcion soltar para que complete o corte la nota larga que se estaba
        sosteniendo. Si la nota quedo cortada, anota el evento "cortada" en
        eventos para mostrarlo en pantalla. Tambien actualiza los atributos
        que lee la pantalla (la energia puede haber cambiado).

        Entra:
            carril: int, carril de la tecla que se solto
            t: float, segundo de la cancion en que se solto
        Sale:
            None
        '''
        resultado = soltar(self.estado, carril, t)
        if resultado == "cortada":
            self.eventos.append((resultado, carril))
        self.sincronizar()