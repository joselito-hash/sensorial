# Reloj de la película. El guion se cuenta en cuadros de 1/25 de segundo y de él salen el video y la canción:
# - En los testimonios el video se salta seis segundos de canción, para que sean cortos.
# - En el sol y en el camioncito la canción toca dos veces la misma frase de cuatro segundos, para que los textos se lean con calma.
FPS = 25; JUNTA, QUITA, OTRA = 4.43, 6.0, 4.0              # de 4.43 brinca a 10.43: los dos son golpes fuertes y el acorde es el mismo
SOL, CAMION, ARBOL = 1110, 1310, 1510                       # cuadro del guion donde empieza cada escena
DURA = 72.0-QUITA+2*OTRA; N = round(DURA*FPS)                 # segundos y cuadros del video
CORTES = ((4.362, 10.362, .012), (48.345, 44.345, .020), (52.345, 48.345, .020))      # la canción: segundo en que se corta, segundo al que brinca y cuánto dura el cruce; siempre justo antes de un golpe fuerte, que tapa la unión
def vid(t):
    """Segundo del guion -> segundo del video."""
    return t if t < JUNTA else max(JUNTA, t-QUITA)
def guion(j):
    """Cuadro del video -> cuadro del guion."""
    return j if j/FPS < JUNTA else j+round(QUITA*FPS)
def musica(t):
    """Segundo del guion -> segundo de la canción que suena en ese momento."""
    return t-OTRA*((t >= SOL/FPS+OTRA)+(t >= CAMION/FPS+OTRA))
