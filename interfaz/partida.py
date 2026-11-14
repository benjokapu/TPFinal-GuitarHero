'''
Pantalla de la partida: dibuja pista, hace bajar las notas sincronizadas con la musica
y muestra la cuenta regresiva
'''
import os
import pygame
import math
from interfaz.pantalla import Pantalla
from niveles.golpes import generar_golpes
from niveles.cascada import generar_dificultades
from interfaz.pausa import Pausa
from interfaz.constantes import (FONDO_OSCURO, COLORES_CARRIL, TEXTOS_RESULTADOS,
                                 LIENZO_ANCHO, ANCHO_CARRIL, Y_LINEA, LIENZO_ALTO,
                                 COLOR_TEXTO, TIEMPO_CAIDA, RADIO_NOTA, TECLAS_CARRIL,
                                 CARRILES_POR_DIFICULTAD, COLOR_RESALTADO, DURACION_TEXTO)

from interfaz.reloj_cancion import RelojCancion
from ValidarNivel import validar_nivl
from interfaz.funciones_provisorias import MotorProvisorio, record
from interfaz.resultados import Resultados
from interfaz.biblioteca import ruta_chart as ruta_del_chart

def golpes_a_notas(golpes):
    '''
    Convierte golpes en notas sueltas
    Un golpe con varios carriles se separa en una nota por carril
    IN:
        golpes: lista de (tiempo, carriles, duracion) con carriles una tupla
    OUT:
        lista de notas (tiempo, carril, duracion) una por cada carril.
    '''
    notas = []
    for tiempo, carriles, duracion in golpes:
        for carril in carriles:
            notas.append((tiempo, carril, duracion))
    return notas

class Partida(Pantalla):
    '''
    Un partida de una cancion en cierta dificultad elegida por jugador
    La posicion de cada nota se calcula en cada frame a partir del tiempo
    de la cancion , asi las notas quedan siempre sincronizadas con la musica
    '''
    def __init__(self, ruta, dificultad):
        '''
        Carga notas y musica, y arma pista

        IN:
            ruta: str, ruta del .wav de la cancion
            dificultad: str, dificultad seleccionada por jugador
        '''
        self.ruta = ruta
        self.dificultad = dificultad

        # el chart se llama igual que la cancion pero con .txt, en la carpeta de charts
        ruta_chart = ruta_del_chart(self.ruta)
        
        # validar_nivl lee el chart y verifica que respete el formato 
        # si esta mal da error y la seleccion de dificultad muestra la pantalla de error
        # devuelve (cancion, beats, notas), nombre de la cancion no se usa
        _, beats, notas_experto = validar_nivl(ruta_chart)
        
        # experto usa las notas tal cual sin cascada
        if self.dificultad == "experto":
            self.notas = notas_experto
        
        else:
            # parte 2 arma las otras dificultades en cascada, como golpes
            # agrupamos notas del experto en golpes
            golpes_experto = generar_golpes(notas_experto)
            # armamos dificil, medio y facil. Nos quedamos con la que eligio el jugador
            golpes = generar_dificultades(golpes_experto, beats)[self.dificultad]
            # separamos acordes en notas para dibujar en la pista
            self.notas = golpes_a_notas(golpes)
        # 3, 4, o 5 carriles segun lo que elija el jugador
        self.cantidad_carriles = CARRILES_POR_DIFICULTAD[self.dificultad]

        # cargamos ahora la cancion pero suena al terminar cuenta regresiva
        pygame.mixer.music.load(self.ruta)
        self.musica_empezo = False
        self.siguiente = None
        self.fuente = pygame.font.Font(None, 48)
        
        # dibujamos un rectangulo por carril para poder usar sus atributos
        # centramos la pista dejando el mismo margen de cada lado
        x_inicio = (LIENZO_ANCHO - self.cantidad_carriles * ANCHO_CARRIL) // 2
        self.carriles = []
        for i in range(self.cantidad_carriles):
            x = x_inicio + i * ANCHO_CARRIL
            self.carriles.append(pygame.Rect(x, 0, ANCHO_CARRIL, Y_LINEA))
        
        # motor de juego. juzgar las teclas y llevar puntaje, combo y energia
        self.motor = MotorProvisorio(self.notas)
        # record de esta cancion en esta dificultad para el HUD
        self.record = record(os.path.basename(self.ruta), self.dificultad)
        # aproximacion de cuando termina la cancion
        self.duracion = beats[-1]

        # resultados que se estan mostrando
        # [resultados, carril, segundos que le quedan]
        self.textos = []

        # declaramos reloj al final para que durante la cuenta regresiva no se cuente
        # como tiempo de cancion
        self.reloj = RelojCancion()

    def actualizar(self, dt):
        '''
        Arranca la musica cuando termina la cuenta regresiva
        le pasa el tiempo al motor, anima los textos de resultado y
        pasa a Resultados cuando termina la partida

        IN:
            dt: float, segundos desde el frame anterior, para desvanecer textos de resultado
        
        OUT:
            pantalla siguiente (Pausa o Resultados) o None para quedarse
        '''
        t = self.reloj.tiempo()
        # t llega a 0 cuando terminan los 3 segundos de cuenta regresiva
        # self.musica_empezo en la condicion hace que no arranque la cancion 
        # en cada frame
        if t >=0 and not self.musica_empezo:
            pygame.mixer.music.play()
            self.musica_empezo = True
        
        # motor detecta las notas falladas mientras pasa el tiempo
        self.motor.actualizar(t)

        # cada resultado nuevo del motor se convierte en texto que se desvanece
        for resultado, carril in self.motor.eventos:
            self.textos.append([resultado, carril, DURACION_TEXTO])
        # vaciamos los eventos para no mostrarlos dos veces
        self.motor.eventos.clear()

        # animacion
        for texto in self.textos:
            texto[2] -= dt
        # guardamos los textos que no se terminaron de desvanecer
        self.textos = [texto for texto in self.textos if texto[2] > 0]

        if self.motor.perdio() or self.motor.termino():
            pygame.mixer.music.stop()
            nombre_cancion = os.path.basename(self.ruta)
            self.siguiente = Resultados(nombre_cancion, self.dificultad, 
                                        self.motor.estadisticas(), self.record,
                                        self.motor.perdio())
        
        # Para evita quedar siempre en la pausa si se pausa una vez la partida
        # reiniciamos el valor de self.siguiente cada vez que actualizamos
        siguiente = self.siguiente
        self.siguiente = None
        return siguiente
    
    def dibujar(self, ventana):
        '''
        Dibuja la pista, las notas y cuenta regresiva. Ademas, botones,
        colas, textos de resultados y el HUD
        
        IN:
            ventana: pygame.Surface, superficie donde dibujamos el frame
        '''
        ventana.fill(FONDO_OSCURO)
        # dibujar carriles cada uno con su color
        for i, carril in enumerate(self.carriles):
            pygame.draw.rect(ventana, COLORES_CARRIL[i], carril, 2)

        # linea de golpe de borde a borde de la pista
        pygame.draw.line(ventana, COLOR_TEXTO, 
                         (self.carriles[0].left, Y_LINEA),
                         (self.carriles[-1].right, Y_LINEA), 4)
        
        # botones rellenos si su tecla esta apretada
        # sino solo el borde
        teclas = pygame.key.get_pressed()
        for i, carril in enumerate(self.carriles):
            # grosor 0 es relleno, otro numero es el ancho del borde
            # radio_nota + 5 es el boton mas grande que la nota para que entre
            # las notas a lo ultimo para que pisen los botones
            grosor = 0 if teclas[TECLAS_CARRIL[i]] else 4
            pygame.draw.circle(ventana, COLORES_CARRIL[i], (carril.centerx, Y_LINEA),
                               RADIO_NOTA + 5, grosor)
        
        # notas: la posicion solo depende del tiempo de la cancion
        t = self.reloj.tiempo()
        # desarmo cada tupla de notas en sus 3 partes.
        for tiempo, carril, duracion in self.notas:
            # fraccion del recorrido que le falta a la nota
            # 1 = recien aparece, 0 = esta en la linea de golpe
            fraccion_restante = (tiempo - t) / TIEMPO_CAIDA
            
            # todavia no aparecio
            if fraccion_restante > 1:
                continue

            # ya paso todo: miramos el final de la nota
            # para que la cola se siga viendo mientras pasa por la linea
            if tiempo + duracion < t:
                continue

            x = self.carriles[carril].centerx

            # nota larga: la cola va desde la cabeza hasta el final de la nota
            # el final se ubica con su propio tiempo
            if duracion > 0:
                fraccion_final = (tiempo + duracion - t) / TIEMPO_CAIDA
                
                # si la cabeza ya paso la linea, la cola arranca en la linea
                y_cabeza = min(Y_LINEA, Y_LINEA * (1 - fraccion_restante))

                # si el final todavia no entro en pantalla la cola llega hasta arriba
                y_final = max(0, Y_LINEA * (1 - fraccion_final))
                ancho_cola = RADIO_NOTA

                # rectangulo angosto centrado en el carril
                pygame.draw.rect(ventana, COLORES_CARRIL[carril],
                                 (x - ancho_cola / 2, y_final, ancho_cola, y_cabeza - y_final))
                
            # dibujamos la cabeza solo mientras no pase la linea de golpe
            if fraccion_restante >= 0:
                y = Y_LINEA * (1 - fraccion_restante)
                pygame.draw.circle(ventana, COLORES_CARRIL[carril], (x, y), RADIO_NOTA)

        # resultados sobre cada carril
        # se desvanece con alpha arrancando en 255 hasta 0
        for resultado, carril, restante in self.textos:
            texto, color = TEXTOS_RESULTADOS[resultado]
            imagen = self.fuente.render(
                texto, True, color
            )
            imagen.set_alpha(int(255 * restante / DURACION_TEXTO))
            x = self.carriles[carril].centerx
            ventana.blit(imagen, imagen.get_rect(center=(x, Y_LINEA - 80)))

        # cuenta regresiva, mientras t sea negativo faltan esos segundos
        # ceil redondea hacia arriba
        if t < 0:
            numero = self.fuente.render(str(math.ceil(-t)), True, COLOR_TEXTO)
            ventana.blit(numero, numero.get_rect(center=(LIENZO_ANCHO // 2, LIENZO_ALTO // 2)))

        self.dibujar_hud(ventana, t)

        
    def pausar(self):
        '''
        Congela t de la cancion y la partida
        '''
        self.reloj.pausar()
        pygame.mixer.music.pause()

    def reanudar(self):
        '''
        Sigue desde donde se pauso
        '''
        self.reloj.reanudar()
        pygame.mixer.music.unpause()

    def manejar_evento(self, evento):
        '''
        Pausar partida con Escape
        Las teclas de los carriles le avisan al motor cuando se aprietan
        y cuando se sueltan

        IN:
            evento: pygame.event.Event, el evento de este frame
        '''
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            self.pausar()
            self.siguiente = Pausa(self)
            return
        # ignora todo lo que no sea presionar o soltar teclas
        if evento.type not in (pygame.KEYDOWN, pygame.KEYUP):
            return

        # nos quedamos con solo las teclas correspondientes a la cantidad de carriles
        # luego si el evento no pertenece a alguna de esas teclas volvemos
        teclas_validas = TECLAS_CARRIL[:self.cantidad_carriles]
        if evento.key not in teclas_validas:
            return
        
        # la posicion de la tecla en la lista es el numero de carril
        carril = teclas_validas.index(evento.key)
        t = self.reloj.tiempo()
        # avisarle al motor el instante en el que sucedio el evento
        if evento.type == pygame.KEYDOWN:
            self.motor.apretar(carril, t)
        else:
            self.motor.soltar(carril, t)
        
        # nota, usamos eventos en lugar de get_pressed porque el motor necesita
        # saber el momento exacto en que se apreto, una sola vez, para ver si fue
        # perfecto, bien o falso. get_pressed solo dice que esta apretada en cada
        # frame, que solo nos sirve para dibujar botones

    def dibujar_hud(self, ventana, t):
        '''
        Dibuja el HUD: la info de la partida a los costados de la pista
        A la izquierda puntaje, record, combo, multiplicador
        A la derecha la barra de energia y el tiempo que queda de cancion
        Los valores los lee el motor asi que se actualizan solos

        IN:
            ventana: pygame.Surface, superficie donde se dibuja
            t: float, tiempo actual de la cancion en segundos
        '''
        # columna izquierda, un texto debajo del otro
        # cada uno 50 pixeles mas abajo
        textos = [
            f"PUNTAJE {self.motor.puntaje}",
            f"RECORD {self.record}",
            f"COMBO {self.motor.combo}",
            f"x{self.motor.multiplicador}"
        ]

        for i, texto in enumerate(textos):
            mensaje = self.fuente.render(
                texto, True, COLOR_TEXTO
            )
            # topleft alinea todos por el borde izquierdo
            ventana.blit(mensaje, mensaje.get_rect(topleft=(20, 20 + i * 50)))
        
        # barra de energia arriba a la derecha
        rectangulo_x = LIENZO_ANCHO - 220
        rectangulo_y = 30
        ancho = 200
        alto = 20
        # recibe de parametro donde dibujar, color, rectangulo y grosor opcional
        pygame.draw.rect(ventana, COLOR_TEXTO, (rectangulo_x, rectangulo_y, ancho, alto), 2)
        # relleno es la energia actual, va de 0 a 100
        # la barra va de 0 a ancho pixeles, energia / 100 es la fraccion llena
        pygame.draw.rect(ventana, COLOR_RESALTADO,(rectangulo_x, rectangulo_y, ancho * self.motor.energia / 100, alto))

        # usamos max y cero para que los segundos restantes jamas sean negativos
        t_restante = max(0, int(self.duracion - t))
        mensaje = self.fuente.render(
            f"{t_restante // 60}:{(t_restante % 60):02d}", True, COLOR_TEXTO
        )
        ventana.blit(mensaje, mensaje.get_rect(topleft=(rectangulo_x, 70)))
