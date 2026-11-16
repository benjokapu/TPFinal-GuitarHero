Puntos = {"perfecto": 100, "bien": 50, "fallada": 0, "nota falsa": 0}
Energia = {"perfecto": 2, "bien": 1, "fallada": -6, "nota falsa": -3}
Contadores = {"perfecto": "perfectos", "bien": "bien", "fallada": "falladas", "nota falsa": "falsas"}

def crear_estado(notas):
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
    if segundos <= 0.050:
        return "perfecto"
    elif segundos <= 0.100:
        return "bien"
    else:
        return "nota falsa"


def multiplicador(combo):
    return min(4, 1 + combo // 10)


def aplicar_resultado(estado, resultado):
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
    for nota in estado["notas"]:
        if nota['carril'] == carril and nota['sosteniendo'] == True:
            return nota
    return None


def soltar(estado, carril, t):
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
    nota['sosteniendo'] = False
    estado["energia"] = min(100, estado["energia"] + 2)
    estado["largas_completadas"] += 1


class Motor:
    def __init__(self, notas):
        self.estado = crear_estado(notas)
        self.eventos = []
        self.t = 0
        self.sincronizar()

    def perdio(self):
        return self.estado['perdio']

    def apretar(self, carril, t):
        resultado = apretar(self.estado, carril, t)
        self.eventos.append((resultado, carril))
        self.sincronizar()

    def actualizar(self, t):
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
        self.puntaje = round(self.estado["puntaje"])
        self.combo = self.estado["combo"]
        self.energia = self.estado["energia"]
        self.multiplicador = multiplicador(self.estado["combo"]) 

    def termino(self):
            for nota in self.estado["notas"]:
                if nota['resultado'] == None or nota['sosteniendo'] == True:
                    return False
            ultima = self.estado['notas'][-1]['tiempo']
            if self.t > ultima + nota['duracion'] + 1.5:
                return True
            return False

    def estadisticas(self):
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
        resultado = soltar(self.estado, carril, t)
        if resultado == "cortada":
            self.eventos.append((resultado, carril))
        self.sincronizar()