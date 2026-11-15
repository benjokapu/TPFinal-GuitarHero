# Guitar Hero - Trabajo Practico Pensamiento Computacional

Explicar brevemento el juego

## Integrantes
- 
- 
- 
- Felipe Leguizamon

## Cómo instalarlo y correrlo


## Parte 1: Archivos de nivel y red neuronal

## Parte 2: Dificultades

## Parte 3: Motor de juego

## Parte 4: Interfaz y pantallas

Todo lo que se ve y se escucha del juego:
- Menus
- Partida
- Pausa
- Resultados
- Generación de niveles
Está todo en la carpeta 'interfaz/'

### Como esta armado
Cada pantalla es una clase que hereda de 'Pantalla' ('interfaz/pantalla.py') y redefine tres metodos:
- 'manejar_evento'
- 'actualizar'
- 'dibujar'
El bucle de 'main.py' no sabe en que pantalla esta. Le pasa los eventos, la actualiza y la dibuja. Para cambiar de pantalla 'actualizar/ devuelve la siguiente. Para que asi sumar una pantalla nueva es solo escribir una clase sin tocar el loop principal.

### Que hace cada archivo
- 'pantalla.py': Clase base con el contrato que toda pantalla cumple
- 'constantes.py': Tamaños, colores, teclas y tiempos compartidos
- 'biblioteca.py': Lee 'canciones/' y agrupa los archivos .wav por genero mediante tests
- 'menu.py': Menu por genero y cancion
- 'seleccion_dificultad.py': Elige la dificultad y muestra el record de cada una
- 'generacion.py': Genera el nivel con la red neuronal si la cancion no tiene chart
- 'partida.py': La partida con pista, notas, botones, HUD y cuenta regresiva
- 'reloj_cancion': Cronometro de la cancion teniendo en cuenta pausas y cuenta regresiva
- 'pausa.py': Pausa con opcion de seguir o volver al menu
- 'resultados.py': Puntaje, precision, estrellas y estadisticas de la partida
- 'error.py': Muestra cualquier error en pantalla y vuelve al menu

### Flujo

1. Comenzamos en el menu principal para seleccionar genero y cancion
2. Luego seleccionamos dificultad
2.1 Generamos si no hay chart
3. Inicia la partida con cuenta regresiva
3.1 Esta la psoibilidad de que se pause la cancion y luego vayamos al paso 5
4. Mostramos resultados y estadisticas
5. Volvemos al menu principal


### Controles
- Menus: flechas o W/A/S/D para desplazarse, ENter para elegir, Escape para retroceder
- Partida: A, S, D, F, G (segun la dificultad). Escape para pausar

#### Imagenes de Fondo
Generadas con Google Gemini