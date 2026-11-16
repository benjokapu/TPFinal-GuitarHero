'''
Clase de Pantalla de Resultados, muestra como le fue al jugador al terminar
o perder una partida, y vuelve al menu
'''
import os
import pygame
from interfaz.pantalla import Pantalla
from interfaz.constantes import (COLOR_TEXTO, LIENZO_ANCHO, COLOR_RESALTADO, FONDO_MENU, FUENTE, NOMBRES_DIFICULTAD)
from interfaz.fondos import cargar_fondo, dibujar_panel


class Resultados(Pantalla):
    '''
    Muestra el puntaje, si se rompio el record, la precision de las notas,
    estrellas y contadores de la partida. Recibe las estadisticas como un dict
    con las mismas claves que el estado del motor
    '''
    def __init__(self, cancion: str, dificultad: str, estadisticas: dict, record_anterior: int, perdio: bool) -> None:
        '''
        IN:
            cancion: str, nombre del archivo de la cancion
            dificultad: str, dificultad jugada
            estadisticas: dict, puntaje, contadores, precision y estrellas
            record_anterior: int, record de la dificultad jugada
            perdio: bool, si termino la partida por falta de energia
        OUT:
            None
        '''
        self.cancion = cancion
        self.dificultad = dificultad
        self.estadisticas = estadisticas
        self.record_anterior = record_anterior
        self.perdio = perdio
        self.fuente_chica = pygame.font.Font(FUENTE, 30)

        self.siguiente = None
        self.fuente = pygame.font.Font(FUENTE, 40)

        # fondo del obelisco oscurecido para que se lea el texto
        self.fondo = cargar_fondo(FONDO_MENU, 110)

    def manejar_evento(self, evento: pygame.event.Event) -> None:
        '''
        Con Return o Escape vuelve al menu
        
        IN:
            evento: pygame.event.Event, evento del frame
        OUT:
            None
        '''

        if evento.type != pygame.KEYDOWN:
            return
        
        if evento.key == pygame.K_RETURN or evento.key == pygame.K_ESCAPE:
            # importamos de manera local para no entrar en circularidad
            from interfaz.menu import Menu
            self.siguiente = Menu()

    def actualizar(self, dt: float) -> Pantalla | None:
        '''
        IN:
            dt: float, segundos desde el frame anterior
        OUT:
            objeto de tipo Menu (que es Pantalla) si se apreto Return o Escape, o None para quedarse
        '''
        return self.siguiente

    def dibujar(self, ventana: pygame.Surface) -> None:
        '''
        Dibuja el titulo, puntaje, precision, estrellas (si no perdio) y los
        contadores de la partida

        IN:
            ventana: pygame.Surface, superficie donde se dibuja
        OUT:
            None
        '''
        ventana.blit(self.fondo, (0, 0))

        # panel detras de los resultados
        panel = pygame.Rect(0, 0, 680, 510)
        panel.midtop = (LIENZO_ANCHO // 2, 115)
        dibujar_panel(ventana, panel)

        # Mostramos si perdio o completo la cancion
        if self.perdio:
            mensaje = self.fuente.render(
               "PERDISTE", True, COLOR_TEXTO
            )
        else:
            mensaje = self.fuente.render(
                "CANCIÓN COMPLETADA", True, COLOR_TEXTO
            )
        ventana.blit(mensaje, mensaje.get_rect(center=(LIENZO_ANCHO//2, 80)))

        # mostramos dificultad
        cancion_dificultad = self.fuente_chica.render(
            f"Cancion: {os.path.splitext(self.cancion)[0]}  |  Dificultad: {NOMBRES_DIFICULTAD[self.dificultad]}", True, COLOR_TEXTO
        )
        ventana.blit(cancion_dificultad, cancion_dificultad.get_rect(center=(LIENZO_ANCHO//2, 150)))

        # mostramos puntaje
        puntaje = self.fuente.render(
            f"PUNTAJE {self.estadisticas['puntaje']}", True, COLOR_TEXTO
        )
        ventana.blit(puntaje, puntaje.get_rect(center=(LIENZO_ANCHO//2, 200)))
        
        # si rompio el record de la dificultad mostramos mensaje
        if self.estadisticas["puntaje"] > self.record_anterior and not self.perdio:
            nuevo_record = self.fuente_chica.render(
                "¡NUEVO RÉCORD!", True, COLOR_TEXTO
            )
            ventana.blit(nuevo_record, nuevo_record.get_rect(center=(LIENZO_ANCHO//2, 245)))

        # mostramos precision
        precision = self.fuente.render(
            f"Precisión: {(self.estadisticas['precision'] * 100):.1f}%", True, COLOR_TEXTO
        )
        ventana.blit(precision, precision.get_rect(center=(LIENZO_ANCHO//2, 290)))

        # estrellas solo si no perdio, llenas segun la cantidad y vacias el resto
        if not self.perdio:
            cantidad = self.estadisticas["estrellas"]
            estrellas = self.fuente.render(
                "*" * cantidad + "-" * (5 - cantidad), True, COLOR_RESALTADO
            )
            ventana.blit(estrellas, estrellas.get_rect(center=(LIENZO_ANCHO//2, 345)))

        # contadores de aciertos
        e = self.estadisticas
        lineas = [
            f"Perfectos: {e['perfectos']}",
            f"Bien: {e['bien']}",
            f"Falladas: {e['falladas']}",
            f"Notas falsas: {e['falsas']}",
            f"Notas largas: {e['largas_completadas']} de {e['largas_total']}",
            f"Combo máximo: {e['combo_max']}",
        ]
        for i, linea in enumerate(lineas):
            texto = self.fuente_chica.render(linea, True, COLOR_TEXTO)
            ventana.blit(texto, texto.get_rect(center=(LIENZO_ANCHO//2, 400 + i * 38)))

        indicacion = self.fuente_chica.render(
            "Enter para volver", True, COLOR_TEXTO
            )
        ventana.blit(indicacion, indicacion.get_rect(center=(LIENZO_ANCHO//2, 680)))
