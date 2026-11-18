# Guitar Hero - Trabajo Practico Pensamiento Computacional

Explicar brevemento el juego

## Integrantes
- Francisco Javier Sabogal
- Benjamin Kapustiansky
- Joaquin Miguel Gomes
- Felipe Leguizamon

## Cómo instalarlo y correrlo
1. Tener instalado Python.
2. Instalar las librerias establecidas en requirements.txt
3. Poner las canciones en formato '.wav' dentro de 'canciones/', agrupadas por género.
4. Correr el juego desde la raíz del proyecto:

## Parte 1: Archivos de nivel y red neuronal
Se encarga de todo lo que entra y sale del disco, y de convertir la salida de la red neuronal en un nivel usable.

### Salida de la red a notas
La red (autochart) devuelve una lista de objetos. Los convertimos a tuplas '(tiempo, carril, duracion)' con este procesamiento:

1. **Redondeo:** los tiempos y duraciones se redondean a 3 decimales.
2. **Separar acordes:** la red devuelve todos los trastes en los que suena un acorde por lo que se divide, en caso de tener mas de un carril, en mas notas de 1 solo carril.
3. **Eliminar repetidas:** se descartan notas duplicadas (mismo tiempo y carril), se queda la de mayor duracion.
4. **Recortar largas:** las notas largas se recortan para que no se interponga con otras.
5. **Ordenar:** la lista final queda ordenada por tiempo.

### Archivos de nivel (`charts/`)
- **Guardar:** cada nivel se escribe como '.txt' en 'charts/', con sus encabezados, beats y una nota por línea.
- **Cargar:** se lee el '.txt' y se valida cada línea (formato, tipos, rangos de tiempo, carril y duración).
- Si algo está mal se lanzan excepciones descriptivas que indican el archivo, la linea y que estaba mal, y la interfaz las muestra en la pantalla de error en vez de romper el juego.

### Puntajes y récord
- 'puntajes.csv' guarda los resultados de cada partida como: "cancion", "dificultad", "puntaje", "precision", "fecha".
- El record de cada canción y dificultad se calcula como el mayor puntaje en una dificultad de una cancion y se muestra en la selección de dificultad.

**Archivos:** 'GenerarNivel.py', 'ValidarNivel', 'Puntajes.py'

## Parte 2: Dificultades
Toma el chart de un nivel (en experto) y crea las otras dificultades en base a la dificultad anterior.

### Preparación
Antes de aplicar los pasos, a cada nota se le calculan:
- **Golpes:** se agrupan las notas simultáneas en golpes.
- **Duración de beat:** el tiempo de un beat segun el tempo de la canción.
- **Lugar:** la posicion del golpe dentro del beat.
- **Importancia:** qué tan relevante es cada golpe, para decidir cuales conservar.

### Pasos en cascada
Cada paso recibe el resultado del anterior:

1. **Separación mínima:** se eliminan golpes que quedan demasiado juntos según la dificultad.
2. **Corridas:** se limitan las secuencias largas de golpes seguidos.
3. **Respiro (solo en difícil):** se dejan pausas después de pasajes intensos.
4. **Traducción de carriles:** se reasignan los carriles a la cantidad disponible en la dificultad elegida.
5. **Acordes:** se simplifican o eliminan según la dificultad.
6. **Notas largas:** se acortan o convierten según corresponda.

**Archivos:** niveles/'cascada.py','dificultades.py','golpes.py'

## Parte 3: Motor de juego
- **Sincronización:** el estado del juego se calcula a partir del tiempo actual de la canción, no de los frames.
- **Juicio de cada tecla:**
  - *Perfecto* y *Bien*: segun la distancia entre el momento de la tecla y el de la nota.
  - *Nota falsa:* se aprieta una tecla donde no habia nota.
  - *Fallada:* la nota pasó sin ser tocada.
- **Notas largas:** tienen tres estados: sosteniendo (la tecla sigue apretada), cortada (se soltó antes de tiempo) y completada.
- **Combo y multiplicador:** el combo sube con cada acierto, se corta con errores, y el multiplicador sube según el combo
- **Energía:** sube con aciertos y baja con errores.
- **Precisión y estrellas:** se calculan al final a partir de los aciertos.
- **Fin de partida:** la partida termina al acabar la canción (victoria) o cuando la energía llega a cero (derrota).

**Archivos:** 'motor.py'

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
- Menus: flechas o W/A/S/D para desplazarse, Enter para elegir, Escape para retroceder
- Partida: A, S, D, F, G (segun la dificultad). Escape para pausar

#### Imagenes de Fondo
Generadas con Google Gemini