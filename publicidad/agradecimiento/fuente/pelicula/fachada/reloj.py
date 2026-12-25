# Reloj de la película. El guion va contado en segundos de la canción; el video se salta seis de ellos para que los testimonios sean cortos.
FPS = 25; JUNTA, QUITA = 4.43, 6.0                          # de 4.43 brinca a 10.43: los dos son golpes fuertes y el acorde es el mismo
DURA = 72.0-QUITA; N = round(DURA*FPS)                        # segundos y cuadros del video
def vid(t):
    """Segundo de la canción -> segundo del video."""
    return t if t < JUNTA else max(JUNTA, t-QUITA)
def guion(j):
    """Cuadro del video -> cuadro del guion."""
    return j if j/FPS < JUNTA else j+round(QUITA*FPS)
