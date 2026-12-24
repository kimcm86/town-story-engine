import sys,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
src,out=sys.argv[1:3];W,H=2048,1152
yy=np.linspace(0,1,H)[:,None,None]
im=Image.fromarray(np.repeat((np.array([112,196,255])*(1-yy*1.5).clip(0,1)+np.array([214,240,255])*(yy*1.5).clip(0,1)).astype('uint8'),W,1)).convert('RGBA')
def layer(f,b=0):
    l=Image.new('RGBA',(W*2,H*2),(0,0,0,0));f(ImageDraw.Draw(l));l=l.resize((W,H),3)
    im.alpha_composite(l.convert('RGBa').filter(ImageFilter.GaussianBlur(b)).convert('RGBA') if b else l)
def el(d,x,y,rx,ry,c): d.ellipse([2*(x-rx),2*(y-ry),2*(x+rx),2*(y+ry)],fill=c)
def clouds(d):
    for x,y,s in ((250,250,1.1),(1760,200,1.2),(1020,140,.9),(90,520,.8),(1960,560,.8)):
        for dx,dy,r in ((-70,10,48),(-20,-18,62),(45,-6,54),(95,16,38)): el(d,x+dx*s,y+dy*s,r*s,r*s*.85,(255,255,255,255))
layer(clouds,1)
layer(lambda d:(el(d,350,1000,800,430,(178,216,240,255)),el(d,1650,1010,850,450,(184,222,236,255))),1)
layer(lambda d:(el(d,980,1150,900,520,(166,226,186,255)),el(d,60,1160,620,470,(150,218,172,255)),el(d,2020,1160,640,480,(150,218,172,255))),1)
L=json.load(open('studio/channel/banner.json'));k=W/L['cam']['width'];cz=L['cam']['z']
top=H/2-(2.2-cz)*k                                   # the meadow starts just behind the back row's feet
layer(lambda d:el(d,1024,top+1500,3400,1500,(136,214,128,255)),1)
fr=Image.open(src).convert('RGBA').resize((W,H),3)
def shadow(d):
    for n,w in L['who'].items(): n=='miso' or el(d,W/2+w['x']*k,H/2-(min(w['z'],0)-w.get('y',0)*.05-cz)*k-(18 if n=='mellow' else 2),62-w['z']*9,13,(52,128,72,125))
layer(shadow,6)
layer(lambda d:el(d,W/2-1.95*k,H/2-(.42-cz)*k,30,8,(52,128,72,130)),4)
rs=np.random.RandomState(4)
def fl(d):
    for i in range(46):
        x,y=rs.uniform(0,W),rs.uniform(880,1130);s=5+6*(y-860)/270;c=[(255,255,255,255),(255,214,120,255),(255,176,206,255),(206,186,255,255)][i%4]
        for q in range(5): el(d,x+s*math.cos(q*1.257),y+s*.8*math.sin(q*1.257),s*.62,s*.55,c)
        el(d,x,y,s*.45,s*.4,(250,190,60,255))
layer(fl)
im.alpha_composite(fr);im.convert('RGB').save(out)
