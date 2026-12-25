# Gesto de la perilla: 25 cuadros a 25 fps (0.96 s). k=0 es el reposo.
import math
MAXIMO = .60
def suave(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def apretar(tau):
    if tau <= 0: return 0.0
    if tau < .12: return MAXIMO*suave(tau/.12)
    if tau < .18: return MAXIMO
    k = tau-.18; v = math.exp(-5.2*k)*math.cos(2*math.pi*.95*k)          # suelta, se infla de más y vuelve
    return MAXIMO*v*(1-suave((tau-.70)/.26)) if tau < .96 else 0.0
def borla(tau):
    if tau <= 0 or tau >= .96: return 0.0
    return 12*math.exp(-2.9*tau)*math.sin(2*math.pi*1.45*tau)*(1-suave((tau-.68)/.28))
def golpe(tau):  # retroceso del frasco completo, en grados
    if tau <= 0 or tau >= .9: return 0.0
    return 1.5*suave(tau/.10)*math.exp(-6.5*max(0, tau-.10))*math.cos(2*math.pi*1.1*max(0, tau-.10))
if __name__ == '__main__':
    for k in range(25): print(k, round(apretar(k*.04), 3), round(borla(k*.04), 2), round(golpe(k*.04), 2))
