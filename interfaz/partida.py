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
from interfaz.constantes import (COLORES_CARRIL, TEXTOS_RESULTADOS, FONDO_OSCURO,
                                 LIENZO_ANCHO, Y_LINEA, LIENZO_ALTO,
                                 COLOR_TEXTO, TIEMPO_CAIDA, RADIO_NOTA, TECLAS_CARRIL,
                                 CARRILES_POR_DIFICULTAD, COLOR_RESALTADO, DURACION_TEXTO,
                                 FONDO_PARTIDA, COLOR_BORDE_PISTA, FUENTE)

from interfaz.reloj_cancion import RelojCancion
from ValidarNivel import cargar_validar_nivl
from motor import Motor
from Puntajes import obtener_record, guardar_puntaje
from interfaz.resultados import Resultados
from interfaz.biblioteca import ruta_chart as ruta_del_chart
from interfaz.pista import proyectar, borde_carril, centro_carril, dibujar_pista
from interfaz.fondos import cargar_fondo, dibujar_panel

def golpes_a_notas(golpes: list) -> list:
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
    def __init__(self, ruta: str, dificultad: str) -> None:
        '''
        Carga notas y musica, y arma pista

        IN:
            ruta: str, ruta del .wav de la cancion
            dificultad: str, dificultad seleccionada por jugador
        OUT:
            None
        '''
        self.ruta = ruta
        self.dificultad = dificultad

        # el chart se llama igual que la cancion pero con .txt, en la carpeta de charts
        ruta_chart = ruta_del_chart(self.ruta)
        
        # cargar_validar_nivl lee el chart y verifica que respete el formato 
        # si esta mal da error y la seleccion de dificultad muestra la pantalla de error
        # devuelve (cancion, beats, notas), nombre de la cancion no se usa
        _, beats, notas_experto = cargar_validar_nivl(ruta_chart)
        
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
        self.fuente = pygame.font.Font(FUENTE, 40)
        # fuentes del HUD, etiquetas chicas, numeros medianos y grandes
        self.fuente_chica = pygame.font.Font(FUENTE, 20)
        self.fuente_media = pygame.font.Font(FUENTE, 30)
        self.fuente_grande = pygame.font.Font(FUENTE, 44)
        
        # x del centro de cada carril sobre la linea de golpe
        # de ahi salen las notas y los botones, proyectados en perspectiva
        self.centros = []
        for i in range(self.cantidad_carriles):
            self.centros.append(centro_carril(i, self.cantidad_carriles))
        
        # fondo de la partida escalado al tamanio del lienzo
        self.fondo = cargar_fondo(FONDO_PARTIDA)

        # motor de juego. juzgar las teclas y llevar puntaje, combo y energia
        self.motor = Motor(self.notas)
        # record de esta cancion en esta dificultad para el HUD
        self.record = obtener_record(os.path.basename(self.ruta), self.dificultad)
        # aproximacion de cuando termina la cancion
        self.duracion = beats[-1]
        # beats de la cancion para los trastes de la pista
        self.beats = beats

        # resultados que se estan mostrando
        # [resultados, carril, segundos que le quedan]
        self.textos = []

        # declaramos reloj al final para que durante la carga del chart
        #  la musica y el fondo no se descuente de la uenta regresiva
        self.reloj = RelojCancion()

    def actualizar(self, dt: float) -> Pantalla | None:
        '''
        Arranca la musica cuando termina la cuenta regresiva
        le pasa el tiempo al motor, anima los textos de resultado y
        pasa a Resultados cuando termina la partida

        IN:
            dt: float, segundos desde el frame anterior, para desvanecer textos de resultado
        
        OUT:
            objeto tipo Pantalla, pantalla siguiente (Pausa o Resultados) o None para quedarse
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
            
            # guardar solo las partidas terminadas sin perder
            if not self.motor.perdio():
                estadisticas = self.motor.estadisticas()
                guardar_puntaje(nombre_cancion, self.dificultad,
                                estadisticas["puntaje"], estadisticas["precision"])
            
            self.siguiente = Resultados(nombre_cancion, self.dificultad, 
                                        self.motor.estadisticas(), self.record,
                                        self.motor.perdio())
        
        # Para evita quedar siempre en la pausa si se pausa una vez la partida
        # reiniciamos el valor de self.siguiente cada vez que actualizamos
        siguiente = self.siguiente
        self.siguiente = None
        return siguiente
    
    def dibujar(self, ventana: pygame.Surface) -> None:
        '''
        Dibuja la pista, las notas y cuenta regresiva. Ademas, botones,
        colas, textos de resultados y el HUD
        
        IN:
            ventana: pygame.Surface, superficie donde dibujamos el frame
        OUT:
            None
        '''
        # pegamos imagen de fondo
        ventana.blit(self.fondo, (0, 0))

        # dibujamos pista en perspectiva con trastes al ritmo de los beats
        t = self.reloj.tiempo()
        dibujar_pista(ventana, self.cantidad_carriles, t, self.beats)

        # linea de golpe de borde a borde de la pista
        izquierda = borde_carril(0, self.cantidad_carriles)
        derecha = borde_carril(self.cantidad_carriles, self.cantidad_carriles)
        pygame.draw.line(ventana, COLOR_TEXTO, (izquierda, Y_LINEA), (derecha, Y_LINEA), 3)

        # botones son elipses sobre la linea de golpe para dar perspectiva
        # son mas anchas que altas porque la pista esta acostada
        # rellenas si su tecla esta apretada
        teclas = pygame.key.get_pressed()
        for i, x in enumerate(self.centros):
            grosor = 0 if teclas[TECLAS_CARRIL[i]] else 5
            ancho = 2 * (RADIO_NOTA + 5)
            boton = pygame.Rect(0, 0, ancho, ancho//2)
            boton.center = (x, Y_LINEA)
            pygame.draw.ellipse(ventana, COLORES_CARRIL[i], boton, grosor)

        # recorremos por indice para poder leer del motor el estado de cada nota
        # si se esta manteniendo o no
        for i in reversed(range(len(self.notas))):
            tiempo, carril, duracion = self.notas[i]
            estado_nota = self.motor.estado["notas"][i]
            # fraccion del recorrido que le falta a la nota
            # 1 = recien aparece, 0 = esta en la linea de golpe
            fraccion_restante = (tiempo - t) / TIEMPO_CAIDA

            # todavia no aparecio
            if fraccion_restante > 1:
                continue
            # ya paso todo, incluida la cola
            if tiempo + duracion < t:
                continue

            x_cerca = self.centros[carril]
            color = COLORES_CARRIL[carril]

            # nota larga: la cola es un trapecio desde la cabeza hasta el final
            # recortado a la parte visible de la pista (entre 0 y 1)
            if duracion > 0:
                fraccion_final = (tiempo + duracion - t) / TIEMPO_CAIDA
                inicio = max(0, fraccion_restante)
                fin = min(1, fraccion_final)
                medio_ancho = RADIO_NOTA / 3
                esquinas = [proyectar(x_cerca - medio_ancho, inicio)[:2],
                            proyectar(x_cerca + medio_ancho, inicio)[:2],
                            proyectar(x_cerca + medio_ancho, fin)[:2],
                            proyectar(x_cerca - medio_ancho, fin)[:2]]
                # color de la cola segun lo que esta pasando con la nota larga
                if estado_nota["sosteniendo"]:
                    # se esta manteniendo: el color mezclado con blanco, mas brillante
                    color_cola = ((color[0] + 255) // 2, (color[1] + 255) // 2, (color[2] + 255) // 2)
                elif estado_nota["resultado"] is not None and t > tiempo:
                    # ya se juzgo y no se mantiene: se corto o se fallo
                    color_cola = (110, 110, 120)
                else:
                    # todavia no llego a la linea
                    color_cola = color
                pygame.draw.polygon(ventana, color_cola, esquinas)

            # dibujamos elipse de color con centro blanco, achicada por la escala
            if fraccion_restante >= 0:
                x, y, escala = proyectar(x_cerca, fraccion_restante)
                ancho = 2 * RADIO_NOTA * escala
                nota = pygame.Rect(0, 0, ancho, ancho * 0.6)
                nota.center = (x, y)
                pygame.draw.ellipse(ventana, color, nota)
                centro = nota.inflate(-ancho / 2, -ancho * 0.3)
                pygame.draw.ellipse(ventana, (255, 255, 255), centro)
        
        # resultados sobre cada carril
        # se desvanece con alpha arrancando en 255 hasta 0
        for resultado, carril, restante in self.textos:
            texto, color = TEXTOS_RESULTADOS[resultado]
            imagen = self.fuente.render(
                texto, True, color
            )
            imagen.set_alpha(int(255 * restante / DURACION_TEXTO))
            x = self.centros[carril]
            ventana.blit(imagen, imagen.get_rect(center=(x, Y_LINEA - 80)))

        # cuenta regresiva, mientras t sea negativo faltan esos segundos
        # ceil redondea hacia arriba
        if t < 0:
            numero = self.fuente.render(str(math.ceil(-t)), True, COLOR_TEXTO)
            ventana.blit(numero, numero.get_rect(center=(LIENZO_ANCHO // 2, LIENZO_ALTO // 2)))

        self.dibujar_hud(ventana, t)

        
    def pausar(self) -> None:
        '''
        Congela t de la cancion y la partida

        IN:
            None
        OUT:
            None
        '''
        self.reloj.pausar()
        pygame.mixer.music.pause()

    def reanudar(self) -> None:
        '''
        Sigue desde donde se pauso

        IN:
            None
        OUT:
            None
        '''
        self.reloj.reanudar()
        pygame.mixer.music.unpause()

    def manejar_evento(self, evento: pygame.event.Event) -> None:
        '''
        Pausar partida con Escape
        Las teclas de los carriles le avisan al motor cuando se aprietan
        y cuando se sueltan

        IN:
            evento: pygame.event.Event, el evento de este frame
        OUT:
            None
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

    def dibujar_hud(self, ventana: pygame.Surface, t: float) -> None:
        '''
        Dibuja el HUD en dos paneles arriba, uno en cada esquina
        
        Izquierda: puntaje, record, multiplicador y combo
        Derecha:  barra de energia y tiempo que queda de cancion
        Los valores los lee del motor asi que se actualizan solos

        IN:
            ventana: pygame.Surface, superficie donde se dibuja
            t: float, tiempo actual de la cancion en segundos
        OUT:
            None
        '''
        # para info secundaria asi no compite con  los numeros
        gris = (160, 165, 190)

        # panel izquierdo, rectangulo de 210x170 pegado a la esquina de arriba
        # 16 pixeles de margen para que no quede pegado
        izquierdo = pygame.Rect(16, 16, 210, 170)

        # primero panel y despues los textos
        dibujar_panel(ventana, izquierdo)

        # etiqueta chica en celeste y abajo el numero grande
        self.escribir(ventana, self.fuente_chica, "PUNTAJE", COLOR_BORDE_PISTA, 34, 26)
        # str() porque render necesita str no int
        self.escribir(ventana, self.fuente_grande, str(self.motor.puntaje), COLOR_TEXTO, 32, 44)
        # record en gris y mas chico, es de referencia
        self.escribir(ventana, self.fuente_chica, f"RECORD {self.record}", gris, 34, 98)

        # multiplicador adentro de un circulo verde centrado con get_rect
        pygame.draw.circle(ventana, COLOR_RESALTADO, (62, 148), 24)
        mult = self.fuente_media.render(f"x{self.motor.multiplicador}", True, FONDO_OSCURO)
        ventana.blit(mult, mult.get_rect(center=(62, 148)))

        self.escribir(ventana, self.fuente_chica, "COMBO", COLOR_BORDE_PISTA, 102, 124)
        self.escribir(ventana, self.fuente_media, str(self.motor.combo), COLOR_TEXTO, 102, 142)

        # panel derecho, LIENZO_ANCHO - 226 es el ancho del panel (210) mas el margen (16)
        # la idea es que quede pegado a la derecha por mas que cambie el lienzo
        derecho = pygame.Rect(LIENZO_ANCHO - 226, 16, 210, 170)
        dibujar_panel(ventana, derecho)
        
        # margen de adentro del panel
        x = derecho.left + 18
        self.escribir(ventana, self.fuente_chica, "ENERGIA", COLOR_BORDE_PISTA, x, 26)

        # barra de energia con fondo gris, relleno segun la energia (0 a 100) y borde
        barra = pygame.Rect(x, 58, 174, 22)
        pygame.draw.rect(ventana, (40, 40, 60), barra, border_radius=11)
        # el color avisa que tan cerca esta de perder
        if self.motor.energia < 30:
            color = (255, 49, 49)
        elif self.motor.energia < 60:
            color = (255, 220, 40)
        else:
            color = (57, 220, 80)
        
        # relleno es la misma barra pero con el ancho dependiendo de la energia
        # la fraccion va entre 0 y 1
        relleno = pygame.Rect(x, 58, barra.width * self.motor.energia / 100, 22)
        pygame.draw.rect(ventana, color, relleno, border_radius=11)
        
        # el borde al final es para que quede arriba del relleno
        # 2 es el grosor, para que no se rellene todo
        pygame.draw.rect(ventana, COLOR_TEXTO, barra, 2, border_radius=11)

        # tiempo que queda, max con 0 para que nunca sea negativo
        self.escribir(ventana, self.fuente_chica, "TIEMPO", COLOR_BORDE_PISTA, x, 98)
        # max para evitar segundos restantes negativo
        t_restante = max(0, int(self.duracion - max(0, t)))
        
        self.escribir(ventana, self.fuente_grande, f"{t_restante // 60}:{t_restante % 60:02d}",
                      COLOR_TEXTO, x - 2, 118)
        
    def escribir(self, ventana: pygame.Surface, fuente: pygame.font.Font, texto: str, color: tuple, x: int, y: int) -> None:
        '''
        Escribe un texto con su esquina de arriba a la izquierda en (x, y)
        
        IN:
            ventana: pygame.Surface, superficie donde se escribe
            fuente: pygame.font.Font, fuente y tamaño del texto
            texto: str, lo que se escribe
            color: tuple, color, (r, g, b) del texto
            x: int, posicion horizontal de la esquina a la izquierda
            y: int, posicion vertical de la esquina a la izquierda
        OUT:
            None
        '''
        imagen = fuente.render(texto, True, color)
        ventana.blit(imagen, (x, y))