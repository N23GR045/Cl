# Sesión 16 · «Paso de rosca» · una sola partitura para imagen y sonido
# 24 fps y 90 BPM: 1 tiempo = 16 fotogramas exactos, 1 compás = 64. El primer golpe cae en el fotograma 1.
FPS, BPM, TIEMPO, F0, FIN = 24, 90, 16, 1, 769
def c(compas, tiempo=1.): return int(round(F0 + ((compas - 1) * 4 + tiempo - 1) * TIEMPO))
CORTES = [0, 57, 89, 129, 249, 369, 385, 417, 445, 513, 577, 641, 697, 769]
NOMBRES = ['Llueven tuercas', 'Demasiado gordo', 'Demasiado fino', 'Uno, dos, tres, cuatro', 'Cada una con el suyo', 'Menos una',
           'Falta uno', 'La mano suelta', 'Entra', 'Baja', 'Todas a la vez', 'El taller entero', 'Tope']
G = 98.1 / FPS ** 2                                # gravedad real, en decímetros por fotograma²
BOTE = [0, 4, 6, 7]                                # rebote 0,5: cada salto dura la mitad (4, 2 y 1 fotogramas)
LLUVIA = [c(1, 1), c(1, 2), c(1, 3), c(1, 4)]
GORDO = [c(2, 1) + k for k in (0, 4, 8, 10, 11)]   # tapa del tornillo, banco y tres botes
FINO = [c(2, 3) + k for k in BOTE]
DEDO = [c(3, 1), c(3, 2), c(3, 3), c(3, 4)]
CLIC_ON, CLIC_OFF = c(4, 1), c(12, 3)
FILA = [c(5, 1) + 16 * i for i in range(7)]
HALLAZGO, SUELTA, ENTRA, TOPE = c(7, 2), c(8, 1) - 8, c(8, 1), c(12, 1)
# melodía del estribillo: (compás, tiempo, tornillo 0-6)
MELO = [(8,1,5),(8,2,4),(8,2.5,3),(8,3.5,4),(8,4,2), (9,1,3),(9,2,2),(9,2.5,1),(9,3.5,2),(9,4,0),
        (10,1,5),(10,2,4),(10,2.5,5),(10,3.5,6),(10,4,5), (11,1,4),(11,2,3),(11,2.5,2),(11,3.5,1),(11,4,2),(11,4.5,4)]
