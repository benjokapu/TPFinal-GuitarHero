'''
Pantalla de generacion, crea con la red neuronal el nivel de una cancion
que todavia no tiene chart, y despues arranca la partida'''
import os
import pygame
from interfaz.pantalla import Pantalla
from interfaz.biblioteca import ruta_chart
from interfaz.partida import Partida
from interfaz.error import Error
from GenerarNivel import generar_nivel
from interfaz.constantes import (COLOR_TEXTO, LIENZO_ANCHO, FONDO_MENU, FUENTE, COLOR_BORDE_PISTA)
from interfaz.fondos import cargar_fondo, dibujar_panel

class GeneracionCancelada(Exception):
    '''
    Para cuando el jugador aprieta ESC mientras se genera el nivel
    '''

class Generacion(Pantalla):
    '''
    Genera con la red neuronal el nivel de una cancion sin chart
    muestra un cartel, llama a la red en el frame siguiente y pasa a la partida
    o a la pantalla de error si falla algo
    '''
    def __init__(self, ruta: str, dificultad: str) -> None:
        '''
        IN:
            ruta: str, ruta del .wav de la cancion sin chart
            dificultad: str, la dificultad que eligio el jugador
        OUT:
            None
        '''
        self.ruta = ruta
        self.dificultad = dificultad
        self.nombre = os.path.splitext(os.path.basename(ruta))[0]
        self.siguiente = None
        self.fuente = pygame.font.Font(FUENTE, 40)
        # la red congela el bucle, mostramos el cartel y recien en el
        # proximo frame genera
        self.mostrado = False
        
        # fondo del obelisco oscurecido para que se lea el texto
        self.fondo = cargar_fondo(FONDO_MENU, 110)
        
        # avance de la red: fraccion de 0 a 1 y que tarea esta haciendo
        self.fraccion = 0
        self.tarea = ""

    def progreso(self, fraccion: float, texto: str) -> None:
        '''
        La red llama a esta funcion mientras genera. Como el bucle de main
        esta frenado esperando a la red dibujamos denuevo la pantalla

        IN:
            fraccion: float, fraccion entre 0.0 y 1.0 de la carga
            texto: str, texto de la tarea actual que esta haciendo la red
        OUT:
            None
        '''
        self.fraccion = fraccion
        self.tarea = texto
        self.dibujar(pygame.display.get_surface())
        pygame.display.flip()

        # leemos los eventos para que la ventana no quede tildada
        # y para ver si el jugador quiere cancelar o cerrar
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                raise GeneracionCancelada

    def actualizar(self, dt: float) -> Pantalla | None:
        '''
        En el primer frame no hace nada y cambia la bandera para dibujar el cartel
        En el segundo genera el nivel y pasa a la partida o pantalla de error si falla

        IN:
            dt: float, segundos desde el frame anterior (no lo usamos)
        OUT:
            la partida, pantalla de error o None para quedarse
        '''
        if not self.mostrado:
            self.mostrado = True
            return None

        try:
            generar_nivel(self.ruta, ruta_chart(self.ruta), self.progreso)
            return Partida(self.ruta, self.dificultad)
        except GeneracionCancelada:
            # importamos aca para evitar el import circular,
            # seleccion_dificultad importa a generacion
            from interfaz.seleccion_dificultad import SeleccionDificultad
            return SeleccionDificultad(self.ruta)
        except Exception as e:
            return Error(str(e))
        
    def dibujar(self, ventana: pygame.Surface) -> None:
        '''
        Muestra el cartel de generacion. Se dibuja en el primer frame
        despues el juego queda quieto con este cartel mientras la red genera

        IN:
            ventana: pygame.Surface, superficie donde dibuja
        OUT:
            None
        '''
        ventana.blit(self.fondo, (0, 0))

        # panel detras de los textos de generacion
        panel = pygame.Rect(0, 0, 640, 260)
        panel.midtop = (LIENZO_ANCHO // 2, 230)
        dibujar_panel(ventana, panel)

        # lista de tuplas con (texto, altura)
        lineas = [
            ("Generando el nivel...", 280),
            (self.nombre, 340),
            (self.tarea, 400),
        ]
        for texto, y in lineas:
            mensaje = self.fuente.render(
                texto, True, COLOR_TEXTO
                )
            ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, y)))

        # barra de progreso: fondo relleno segun la fraccion y borde
        # la creamos en 0,0 pero despues la centramos en x dentro del panel
        # y abajo de los textos
        barra = pygame.Rect(0, 0, 400, 24)
        barra.center = (LIENZO_ANCHO // 2, 455)
            
        # fondo gris oscuro que muestra cuanto le queda a la red
        pygame.draw.rect(ventana, (40, 40, 60), barra, border_radius=12)
            
        # el ancho depende del avance en funcion de la fraccion (0-1)
        relleno = pygame.Rect(barra.left, barra.top, barra.width * self.fraccion, barra.height)
        pygame.draw.rect(ventana, COLOR_BORDE_PISTA, relleno, border_radius=12)
            
        # borde al final con grosor 2 para que no rellene todo
        # con ese radio las puntas quedan redondeadas
        pygame.draw.rect(ventana, COLOR_TEXTO, barra, 2, border_radius=12)
            