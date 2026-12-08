from PIL import Image, ImageDraw, ImageFont
import sys
D='out'
F=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
names=[('frente','FRENTE'),('tres_cuartos','3/4'),('perfil','PERFIL'),('espalda','ESPALDA')]
crop=(40,40,520,860)  # recorte común: misma escala en las 4
W=4*480+2*60; H=820+260
c=Image.new('RGB',(W,H),(232,231,227)); d=ImageDraw.Draw(c)
for k,(n,t) in enumerate(names):
    im=Image.open(f'{D}/s10-{n}.png').convert('RGB').crop(crop)
    x=60+k*480; c.paste(im,(x,90))
    d.text((x+12,100),t,font=F(22,True),fill=(30,30,30))
# líneas de altura comunes (cabeza, hombro, cintura, rodilla, suelo) medidas en el render frontal
for y,lab in [(109,'coronilla'),(244,'hombro'),(429,'cintura'),(604,'rodilla'),(809,'suelo')]:
    yy=90+y-40
    for x in range(60,W-60,14): d.line([(x,yy),(x+7,yy)],fill=(200,150,30),width=1)
    d.text((W-58,yy-8),lab,font=F(13),fill=(120,90,20),anchor='ra')
d.rectangle([0,0,W,70],fill=(17,18,20))
d.text((60,20),'VERA · hoja de personaje (maqueta 3D, original)',font=F(28,True),fill=(255,200,61))
d.text((W-60,26),'IA Visual · Sesión 10',font=F(18),fill=(200,200,200),anchor='ra')
y0=90+820+20
pal=[('#C8916E','piel'),('#7A3B1E','pelo cobrizo'),('#D99A12','chaqueta mostaza'),('#34363A','sudadera grafito'),('#6B6E70','pantalón gris'),('#4A3022','botas marrón'),('#B3261E','trapo rojo')]
for i,(h,l) in enumerate(pal):
    x=60+i*270; d.rectangle([x,y0,x+40,y0+40],fill=h); d.text((x+50,y0+2),l,font=F(14,True),fill=(30,30,30)); d.text((x+50,y0+22),h,font=F(13),fill=(90,90,90))
anc=['1 · rapado en el lado izquierdo, flequillo a su derecha','2 · manga izquierda remangada, derecha bajada','3 · trapo rojo en el bolsillo trasero derecho','4 · llave colgada a la derecha del cinturón','5 · capucha grafito caída sobre la espalda']
for i,a in enumerate(anc):
    d.text((60+(i%3)*640,y0+70+(i//3)*30),a,font=F(16),fill=(30,30,30))
c.save(f'{D}/s10-hoja.png')
c.resize((W//2,H//2)).save(f'{D}/check2.jpg')
