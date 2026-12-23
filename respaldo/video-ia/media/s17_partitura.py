# Partitura única de «Dieciocho llaves» (sesión 17). La leen la escena de Blender, el sonido y los rótulos.
# 90 pulsaciones por minuto a 24 fotogramas: un tiempo = 16 fotogramas.
FPS, BPM = 24, 90
T = 16
TOTAL = 28 * T          # 448 fotogramas = 18,67 s

# Planos: (inicio, fin, cámara, función)
PLANOS = [
    (0,      2*T,   'tablero',   'Gancho · 18 llaves, una tiembla'),
    (2*T,    5*T,   'calle',     'Contexto · la ciudad, a oscuras'),
    (5*T,    7*T,   'taller',    'Promesa 1 · se sube la persiana'),
    (7*T,    9*T,   'taxi',      'Promesa 2 · se enciende el taxi'),
    (9*T,    11*T,  'patrulla',  'Promesa 3 · destellos en el asfalto'),
    (11*T,   13*T,  'hospital',  'Promesa 4 · la cruz parpadea'),
    (13*T,   15*T,  'alta',      'Aceleración · ventanas a corcheas'),
    (15*T,   17*T,  'contra',    'Aceleración · la calle entera'),
    (17*T,   int(19.5*T), 'llave', 'Silencio · la última llave viene a ti'),
    (int(19.5*T), int(23.5*T), 'titulo', 'Golpe · título'),
    (int(23.5*T), TOTAL, 'final', 'Salida · la ciudad encendida'),
]

# Golpes que se ven y se oyen (fotograma, tipo)
GOLPES = [(4, 'tintineo'), (20, 'tintineo')]
GOLPES += [(5*T + 8, 'persiana'), (7*T + 8, 'cartel'), (7*T + 12, 'motor'),
           (9*T + 8, 'destellos'), (11*T + 8, 'zumbido')]
VENTANAS = [13*T + i*8 for i in range(8)] + [15*T + i*4 for i in range(8)]   # corcheas y luego semicorcheas
GOLPES += [(f, 'clic') for f in VENTANAS]
SILENCIO = (17*T, int(19.5*T))          # 2,5 tiempos sin música antes del título
GOLPES += [(17*T + 14, 'roce'), (int(19.5*T), 'impacto'), (int(23.5*T), 'acorde')]

# Rótulos: (inicio, fin, texto, estilo)
ROTULOS = [
    (4,      2*T,    '18 llaves.', 'grande'),
    (2*T+4,  3*T+12, 'Una ciudad entera.', 'medio'),
    (3*T+12, 5*T,    'Y nadie ha cogido ninguna.', 'medio'),
    (5*T+8,  7*T,    'Rol serio.', 'medio'),
    (7*T+8,  9*T,    'Caos, el justo.', 'medio'),
    (9*T+8,  11*T,   'Gratis.', 'medio'),
    (11*T+8, 13*T,   'Nadie paga para ganar.', 'medio'),
    (13*T+4, 17*T,   'Lo que hagas en la beta\nse queda.', 'medio'),
    (17*T+10, int(19.5*T), 'La primera es para ti.', 'medio'),
    (int(19.5*T), int(23.5*T), 'NATURAL\nLIFE RP', 'titulo'),
    (int(23.5*T)+4, TOTAL, 'Beta abierta · 18 plazas\nSin whitelist\nEntra por el Discord', 'cierre'),
]
AVISO = 'Recreación en 3D · no son imágenes del servidor'
