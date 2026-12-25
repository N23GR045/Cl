# Partitura de «Cuatro humos» · sesión 18 · Laboratorio de Vídeo IA
# Una sola fuente de tiempos para previs, sonido y montaje.
# 90 ppm a 24 fps: un tiempo = 16 fotogramas exactos.
FPS = 24
T = 16                      # fotogramas por tiempo
TOTAL = 41 * T              # 656 fotogramas = 27,33 s

# (nombre, inicio, fin) en fotogramas
PLANOS = [
    ('P1_gancho',   0,       2 * T),    # humo azul ya saliendo, macro
    ('P2_tuerca',   2 * T,   6 * T),    # Tuerca cae junto al escape
    ('P3_blanco',   6 * T,  13 * T),    # blanco fino en frío  -> hueco para clip real
    ('P4_espeso',  13 * T,  20 * T),    # blanco espeso que no se va
    ('P5_azul',    20 * T,  27 * T),    # azul: aceite
    ('P6_negro',   27 * T,  34 * T),    # negro: mezcla rica
    ('P7_silencio',34 * T,  36 * T),    # pausa antes del cierre
    ('P8_cierre',  36 * T,  41 * T),    # los cuatro colores y la imagen final
]

# Voz (vidIQ, voz Carolina, castellano). Duraciones medidas en el archivo generado.
# Cada frase entra 4–6 fotogramas después del cambio visual: primero el gesto, luego la frase.
VOZ = [
    (36,  2.59, 'El color del humo te dice qué le pasa.'),
    (102, 4.13, 'Blanco y fino al arrancar en frío: es agua. Normal.'),
    (214, 4.13, 'Blanco y espeso, y no se va: puede ser refrigerante.'),
    (326, 3.87, 'Azul: está quemando aceite. Que lo revisen pronto.'),
    (438, 4.13, 'Negro: sobra gasolina o falta aire. Mira el filtro.'),
    (582, 2.27, 'Guárdalo para la próxima mañana fría.'),
]

# Humo: (fotograma de inicio, fin, tipo). Cada tipo tiene color, densidad y vida.
HUMO = [
    (0,   96,  'azul'),     # el gancho adelanta el caso azul
    (100, 200, 'fino'),
    (210, 320, 'espeso'),
    (322, 432, 'azul'),
    (434, 544, 'negro'),
]
TIPOS = {   # color, opacidad máxima, tamaño final, vida en fotogramas, cada cuántos fotogramas sale un soplo
    'fino':   ((0.92, 0.94, 0.97), 0.20, 0.45, 22, 6),
    'espeso': ((0.90, 0.90, 0.90), 0.50, 0.85, 60, 3),
    'azul':   ((0.45, 0.58, 0.85), 0.42, 0.72, 44, 4),
    'negro':  ((0.03, 0.03, 0.03), 0.60, 0.75, 40, 3),
}

# Veredictos (color del semáforo)
VERDE, AMBAR, ROJO = (70, 200, 120), (255, 200, 61), (235, 70, 55)

# Rótulos: (inicio, fin, línea grande, línea pequeña, color de la pastilla o None)
ROTULOS = [
    (0,   32,  '¿De qué color sale tu humo?', None, None),
    (100, 208, 'Blanco y fino', 'Normal si se va en minutos', VERDE),
    (214, 320, 'Blanco y espeso', 'Al taller ya', ROJO),
    (326, 432, 'Azul', 'Que lo revisen pronto', AMBAR),
    (438, 544, 'Negro', 'Empieza por el filtro de aire', AMBAR),
    (582, 656, 'Guárdalo para la próxima mañana fría', None, None),
]
AVISO_P4 = (250, 320, 'Si sale humo o vapor del capó: para en un sitio seguro y apaga.')
HUECO_P3 = (96, 208, 'Aquí va tu clip real: tu escape en frío, 4 s')
AVISO_IA = 'Recreación en 3D · Averías Comunes'
