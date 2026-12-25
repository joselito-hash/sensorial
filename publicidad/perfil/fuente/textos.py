# Textos del perfil y del video, con el límite de letras de cada app. exportar.py revisa los límites y escribe textos.md.
import re
ETIQ = '#perfumes #perfumesmexico #perfumesarabes #feliznavidad #regalosdenavidad'
T = [
 ('Nombre de usuario', 'para las dos apps', 24, 'sensorialboutique'),
 ('Nombre', 'para las dos apps', 30, 'Sensorial Boutique | Perfumes'),
 ('Descripción de la cuenta en Instagram', '', 150, 'Perfumes de diseñador, árabes y de nicho\nDinos a qué te gusta oler y te ayudamos a elegir\nHasta 5 pagos quincenales\nPide por WhatsApp ↓'),
 ('Descripción de la cuenta en TikTok', '', 80, 'Perfumes de diseñador y árabes. Te ayudamos a elegir. WhatsApp 56 5056 9410'),
 ('Enlace de WhatsApp', 'título: Pide por WhatsApp', 0, 'https://wa.me/525650569410'),
 ('Enlace de la página', 'título: Ver el catálogo', 0, 'https://sensorial-azure.vercel.app/'),
 ('Video en Instagram', '', 2200, 'Les escribimos una carta de Navidad. Súbanle al volumen.\n\nA quienes nos compraron por primera vez, a quienes volvieron y a quienes nos recomendaron: gracias por confiar en nosotros. Sus mensajes nos alegraron más de un día.\n\nQue pasen estos días con la gente que más quieren. ¡Feliz Navidad!\n\n¿Les tocó perfume esta Navidad? Cuéntennos cuál.\n\n'+ETIQ),
 ('Video en TikTok', '', 2200, 'Le escribimos una carta de Navidad a quienes nos compraron este año. Súbele al volumen. ¿Te tocó perfume? Cuéntanos cuál. '+ETIQ),
 ('Banner 1, el de "Dinos y te damos opciones"', 'se publica primero', 2200, 'Si no sabes qué perfume pedir, mándanos mensaje. Cuéntanos cuál ya te gusta o a qué quieres oler, dulce, fresco o intenso, y te ayudamos a elegir. El WhatsApp está en nuestro perfil.'),
 ('Banner 2, el del logo', 'se publica después', 2200, 'Somos Sensorial Boutique. Vendemos perfumes de diseñador, árabes y de nicho, con hasta 5 pagos quincenales. El catálogo está en el enlace del perfil.'),
 ('Banner 3, el de "¿A qué quieres oler?"', 'se publica al final', 2200, '¿Dulce, fresco, floral o amaderado? Escríbelo en los comentarios y te recomendamos un perfume.'),
]
def revisa():
    """Lista de problemas: textos muy largos, guiones largos, emojis o más de cinco etiquetas."""
    mal = []
    for t, _, lim, s in T:
        if lim and len(s) > lim: mal.append(f'{t}: tiene {len(s)} letras y caben {lim}')
        if re.search('[\u2013\u2014]', s): mal.append(f'{t}: trae guion largo')
        if re.search('[\U0001F300-\U0001FAFF]', s): mal.append(f'{t}: trae emoji')
        if len(re.findall(r'#\w+', s)) > 5: mal.append(f'{t}: trae más de cinco etiquetas')
    return mal
def hoja(): return '# Textos para copiar\n\n'+'\n'.join(f'## {t}\n'+(f'{nota[0].upper()+nota[1:]}.\n' if nota else '')+f'\n```\n{s}\n```\n' for t, nota, _, s in T)
