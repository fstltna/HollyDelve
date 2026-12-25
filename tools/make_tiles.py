#!/usr/bin/env python3
"""Draws HollyDelve's tileset (all original art) and writes:
   gfx/tiles.png  gfx/tiles_dim.png  src/tiles.hws
   Needs: pip install cairocffi pillow numpy"""
import cairocffi as cairo, math, random, os
import numpy as np
from PIL import Image, ImageFilter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=32; COLS=16; T=[]
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def mix(a,b,t): a,b=rgb(a),rgb(b); return '#'+''.join('%02x'%round(255*(x+(y-x)*t)) for x,y in zip(a,b))
lt=lambda c,t=.35: mix(c,'#ffffff',t)
dk=lambda c,t=.35: mix(c,'#000000',t)
class G:
    def __init__(s):
        s.f=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S); s.c=cairo.Context(s.f)
        s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND)
    def col(s,c,a=1): s.c.set_source_rgba(*rgb(c),a)
    def e(s,x,y,rx,ry,c,a=1,rot=0):
        k=s.c; k.save(); k.translate(x,y); k.rotate(rot); k.scale(rx,ry); k.arc(0,0,1,0,7); k.restore(); s.col(c,a); k.fill(); return s
    def r(s,x,y,w,h,c,a=1): s.c.rectangle(x,y,w,h); s.col(c,a); s.c.fill(); return s
    def p(s,pts,c,a=1):
        s.c.move_to(*pts[0]); [s.c.line_to(*q) for q in pts[1:]]; s.c.close_path(); s.col(c,a); s.c.fill(); return s
    def l(s,pts,c,w=2,a=1):
        s.c.move_to(*pts[0]); [s.c.line_to(*q) for q in pts[1:]]; s.col(c,a); s.c.set_line_width(w); s.c.stroke(); return s
    def cv(s,x0,y0,x1,y1,x2,y2,x3,y3,c,w=2):
        s.c.move_to(x0,y0); s.c.curve_to(x1,y1,x2,y2,x3,y3); s.col(c); s.c.set_line_width(w); s.c.stroke(); return s
    def a(s,x,y,r,t0,t1,c,w=2): s.c.new_path(); s.c.arc(x,y,r,t0,t1); s.col(c); s.c.set_line_width(w); s.c.stroke(); return s
    def eye(s,x,y,c='#fff3b0',r=1.5): return s.e(x,y,r,r,c).e(x+.3,y+.2,r*.45,r*.45,'#101010')
    def img(s):
        a=np.frombuffer(s.f.get_data(),np.uint8).reshape(S,S,4).astype(float); al=a[...,3:4]/255
        c=np.where(al>0,a[...,:3]/np.maximum(al,1e-6),0)[...,::-1]
        return Image.fromarray(np.dstack([np.clip(c,0,255),a[...,3]]).round().astype(np.uint8),'RGBA')
def outline(im,col=(16,12,20)):
    al=im.getchannel('A'); o=al.filter(ImageFilter.MaxFilter(3)); b=Image.new('RGBA',im.size,col+(0,)); b.putalpha(o.point(lambda v:int(v*.9)))
    return Image.alpha_composite(b,im)
def add(n,g,sprite=True): im=g.img(); T.append((n,outline(im) if sprite else im))

# ---------- terrain, three depth themes -------------
def noise(g,c,n,seed,dark=.25,light=.12):
    R=random.Random(seed)
    for _ in range(n):
        x,y=R.uniform(0,32),R.uniform(0,32); r=R.uniform(.6,2)
        g.e(x,y,r*1.4,r,dk(c,dark) if R.random()<.6 else lt(c,light),.5)
    return g
def floor(c,seed,style):
    g=G().r(0,0,32,32,c); noise(g,c,26,seed)
    if style==1:
        for q in (0,16): g.l([(0,q+.5),(32,q+.5)],dk(c,.3),1).l([(q+(8 if q else 0)+.5,q),(q+(8 if q else 0)+.5,q+16)],dk(c,.3),1)
    if style==2:
        g.l([(5,3),(12,11),(9,19),(17,27)],dk(c,.4),1).l([(12,11),(22,8)],dk(c,.4),1)
    return g
def walltop(c,seed): 
    g=G().r(0,0,32,32,c); noise(g,c,34,seed,.35,.10); return g
def wallface(top,c,seed,moss=None):
    g=G().r(0,0,32,32,c); R=random.Random(seed)
    g.r(0,0,32,8,top).l([(0,8),(32,8)],lt(top,.25),1.5)
    for row,y in enumerate((9,16.5,24)):
        off=(row%2)*8-4
        for i in range(3):
            x=off+i*14; k=mix(c,'#ffffff',R.uniform(0,.13))
            g.r(x+.7,y+.7,12.6,6.3,k).l([(x+1.5,y+1.4),(x+12.5,y+1.4)],lt(k,.22),1)
    g.r(0,29.5,32,2.5,'#000000',.45)
    if moss:
        for x in (4,11,19,26): g.l([(x,8),(x+R.uniform(-1,1),R.uniform(12,22))],moss,2)
    return g
themes=[('#5b4d42','#2f2823','#7d6a58',None,0),('#46544f','#20302c','#5f776d','#6f9a4d',1),('#473d58','#1f1830','#665583',None,2)]
for i,(f,w,b,m,st) in enumerate(themes):
    add(f'FLOOR{i}A',floor(f,10+i,st),0); add(f'FLOOR{i}B',floor(f,50+i,st),0)
    add(f'TOP{i}',walltop(w,20+i),0); add(f'FACE{i}',wallface(w,b,30+i,m),0)
gr='#4f7a3c'
def grass(seed,fl=False):
    g=G().r(0,0,32,32,gr); noise(g,gr,20,seed,.18,.1); R=random.Random(seed)
    for _ in range(9):
        x,y=R.uniform(2,30),R.uniform(5,30); g.l([(x,y),(x-1.3,y-3.5)],lt(gr,.18),1).l([(x,y),(x+1.5,y-3)],dk(gr,.2),1)
    if fl:
        for x,y,c in((8,9,'#f3d36b'),(22,20,'#e7e4f5'),(12,25,'#e58aa0')): g.e(x,y,2,2,c).e(x,y,.8,.8,'#8a5a20')
    return g
add('GRASSA',grass(1),0); add('GRASSB',grass(2,True),0)
g=G().r(0,0,32,32,'#a58a62'); noise(g,'#a58a62',30,3); add('PATH',g,0)
g=grass(4); g.e(17,28,9,3,'#000000',.3).r(14,20,4,9,'#6a4529').e(16,13,11,10,'#2f5c33').e(12,11,6,5,'#3f7741').e(20,9,5,4,'#4b8a4a'); add('TREE',g,0)
g=G().r(0,0,32,32,'#2f6385')
for y in(6,15,24): g.cv(3,y,9,y-4,13,y+4,20,y,'#6fa9c4',1.4).cv(17,y+5,21,y+2,25,y+8,30,y+4,'#4f8aa9',1.2)
add('WATER',g,0)
g=G().r(0,0,32,32,'#8a4233')
for r in range(4):
    for i in range(-1,5): g.e(i*8+(r%2)*4+4,r*8+3,4.4,6,mix('#a5523d','#7a3527',r/4)).a(i*8+(r%2)*4+4,r*8+3,4.2,.2,2.9,'#5d271c',1)
add('ROOF',g,0)
def house(): 
    g=G().r(0,0,32,32,'#d9c49a'); noise(g,'#d9c49a',14,8,.1,.1)
    return g.r(0,0,32,4,'#6b4630').r(0,28,32,4,'#7f7a70').r(0,0,3,32,'#6b4630').r(29,0,3,32,'#6b4630')
g=house().r(9,9,14,12,'#6b4630').r(11,11,10,8,'#ffd977').r(15.3,11,1.4,8,'#6b4630').r(11,14.3,10,1.4,'#6b4630'); add('HOUSE',g,0)
def sign(i):
    g=house().r(9,13,14,19,'#4d3020').r(11,15,10,17,'#7c4f2e').e(19,24,1.2,1.2,'#f0c859').e(16,7.5,7,6.8,'#3a2618').e(16,7.5,6,5.8,'#f1e3bf')
    [lambda:g.e(16,8.5,3.6,2.6,'#b9793c').l([(14,7.5),(15,6.7)],'#7b4a1e',1).l([(16.5,7.5),(17.5,6.7)],'#7b4a1e',1),
     lambda:g.l([(13,11),(19,4)],'#6d7683',2).l([(13,7.6),(16.4,10.8)],'#8a5a20',1.7),
     lambda:g.p([(12.5,4),(19.5,4),(19.5,8),(16,12),(12.5,8)],'#54779c'),
     lambda:g.e(16,9.2,2.8,2.8,'#c04552').r(15,3.8,2,3,'#c04552'),
     lambda:g.r(13,4.5,6,6.5,'#c9a45c').l([(14,6.5),(18,6.5)],'#5b3d1c',1).l([(14,8.7),(17,8.7)],'#5b3d1c',1),
     lambda:g.e(16,6.6,1.8,2.8,'#f2a02c').r(15,8.5,2,3,'#a6a08f')][i]()
    return g
for i in range(6): add(f'SHOP{i}',sign(i),0)

# ---------- features (transparent overlays) -------------
g=G().r(3,2,26,30,'#3b2618').r(5,4,22,28,'#7d5130')
for x in(10.5,16,21.5): g.l([(x,4),(x,32)],'#5a3820',1)
g.r(5,9,22,2.5,'#4b4f57').r(5,23,22,2.5,'#4b4f57').e(23,17,1.7,1.7,'#e3b64f'); add('DOOR',g)
g=G().r(3,2,26,4,'#3b2618').r(3,2,5,30,'#7d5130').r(6.5,2,1.5,30,'#4e311c').r(27,2,2,30,'#3b2618'); add('DOOROPEN',g)
def stairs(up):
    g=G().r(3,3,26,26,'#16121c')
    for i in range(5):
        c=mix('#c5b9a5','#3a3440',(4-i)/4 if up else i/4); x=4+i*2.2 if not up else 4; w=24-i*(4.4 if not up else 0)
        g.r(4+i*1.6,4+i*5,24-i*3.2,4,c)
    a='#f4cf5c'
    return g.p([(16,10),(22,18),(10,18)] if up else [(10,14),(22,14),(16,22)],a)
add('STAIRDN',stairs(0)); add('STAIRUP',stairs(1))
g=G()
for x,y,r in((9,22,7),(22,23,8),(16,14,7),(12,28,4),(25,14,4)): g.e(x,y,r,r*.8,'#6f675e').e(x-r*.25,y-r*.3,r*.5,r*.3,'#958b7e')
add('RUBBLE',g)
g=G().l([(1,24),(9,18),(15,21),(24,11),(31,9)],'#b9c4cf',3).l([(9,18),(12,10)],'#b9c4cf',2); add('VEIN',g,0)
g=G().l([(1,24),(9,18),(15,21),(24,11),(31,9)],'#b08a2f',3)
for x,y in((8,18),(15,21),(24,11),(13,11),(21,24)): g.p([(x,y-4),(x+3,y),(x,y+4),(x-3,y)],'#ffd84d').p([(x,y-4),(x+3,y),(x,y)],'#fff3b5')
add('VEINGOLD',g,0)
add('TRAP_PIT',G().e(16,18,12,9,'#6d5b49').e(16,19,10.5,7.3,'#0d0a10').l([(11,24),(12,17)],'#9da3ab',1.5).l([(17,25),(17,18)],'#9da3ab',1.5).l([(22,23),(21,17)],'#9da3ab',1.5))
add('TRAP_DART',G().r(7,7,18,18,'#6b6f78').r(9,9,14,14,'#8a8f99').e(12,12,1.8,1.8,'#111111').e(20,12,1.8,1.8,'#111111').e(16,16,1.8,1.8,'#111111').e(12,20,1.8,1.8,'#111111').e(20,20,1.8,1.8,'#111111'))
add('TRAP_GAS',G().e(16,20,10,7,'#4c5a3a').l([(10,18),(22,18)],'#1b2413',2).l([(10,22),(22,22)],'#1b2413',2).e(12,11,4,3,'#9fd05e',.8).e(19,8,5,3.5,'#9fd05e',.7))
add('TRAP_RUNE',G().a(16,16,11,0,7,'#8f6bff',2).p([(16,6),(24,21),(8,21)],'#8f6bff',.35).l([(16,7),(24,21),(8,21),(16,7)],'#d5c4ff',1.6))
add('TRAP_DOOR',G().r(5,5,22,22,'#0c0910').p([(5,5),(27,5),(23,12),(9,12)],'#835734').l([(16,5),(16,12)],'#55351d',1))

# ---------- items -------------
st='#c9d2de'; wd='#8a5a32'; gd='#e6b84a'
def blade(w,L,c=st): 
    g=G(); d=L*.707; x0,y0=9,23
    g.p([(x0-w*.6,y0-w*.6),(x0+w*.6,y0+w*.6),(x0+d+w*.4,y0-d+w*.4),(x0+d+2,y0-d-2),(x0+d-w*.4,y0-d-w*.4)],c).l([(x0+1,y0-1),(x0+d,y0-d)],lt(c,.6),1)
    return g.l([(x0-3.5,y0-4.5),(x0+4.5,y0+3.5)],gd,3).l([(x0,y0),(5,27)],wd,3)
add('I_DAGGER',blade(3,13)); add('I_SWORD',blade(4,21)); add('I_GREATSWORD',blade(6,24,'#a9c3df'))
add('I_AXE',G().l([(7,27),(21,8)],wd,3).p([(17,5),(27,6),(28,17),(21,14)],st).l([(27,6),(28,17)],'#ffffff',1.4))
add('I_MACE',G().l([(7,26),(20,12)],wd,3).e(21,10,6.5,6.5,'#8f96a3').e(19,8,2.4,2,'#d7dce4').e(26,6,1.6,1.6,st).e(28,12,1.6,1.6,st).e(19,3.8,1.6,1.6,st))
add('I_SPEAR',G().l([(5,28),(23,9)],wd,2.6).p([(20,8),(28,3),(24,12)],st))
add('I_STAFF',G().l([(8,28),(20,8)],'#6d4a8f',3).e(21,7,4.5,4.5,'#7fe0d2').e(20,5.8,1.5,1.5,'#ffffff'))
add('I_PICK',G().l([(9,28),(19,9)],wd,3).cv(6,12,12,3,24,3,29,15,'#8f96a3',3.6))
add('I_BOW',G().cv(9,4,27,8,27,24,9,28,wd,3).l([(9,4),(9,28)],'#e9e2cf',1).l([(5,16),(22,16)],'#d9c08a',1.5).p([(22,13),(27,16),(22,19)],st))
add('I_SLING',G().cv(7,5,8,24,24,28,25,6,'#a5794c',2).e(16,22,6,4,'#6f4a2b').e(16,20.5,3.5,3.2,'#b8b8b8'))
g=G()
for i in(0,5,10): g.l([(6+i,26),(17+i,9)],'#c79a5c',1.8).p([(15+i,9),(20+i,4),(19.5+i,11)],st).l([(5+i,27),(7.5+i,23)],'#d65b4a',3)
add('I_ARROW',g)
add('I_STONE',G().e(11,20,5,4.4,'#9b958c').e(21,21,5,4,'#827c74').e(16,13,5,4.2,'#b3aca1'))
def torso(c,tr,kind):
    g=G().p([(5,8),(12,5),(20,5),(27,8),(28,15),(23,15),(23,28),(9,28),(9,15),(4,15)],c).p([(12,5),(20,5),(16,10)],dk(c,.5))
    if kind==1:
        for y in range(12,28,4):
            for x in range(11,23,4): g.a(x+(y//4%2)*2,y,1.6,0,3.1,lt(c,.4),1)
    if kind==2: g.l([(16,11),(16,28)],dk(c,.3),1.4).e(13,14,3,3,lt(c,.35),.8).r(9,21,14,2,tr)
    if kind==0: g.l([(16,10),(16,28)],dk(c,.4),1.2).r(9,20,14,2.6,tr)
    return g
add('I_ROBE',torso('#6a5fae',gd,0).p([(9,24),(23,24),(26,30),(6,30)],'#6a5fae')); add('I_LEATHER',torso('#97663a','#4f3018',0)); add('I_MAIL',torso('#828c9a',gd,1)); add('I_PLATE',torso('#a9bacd',gd,2))
add('I_SHIELD',G().p([(5,6),(16,3),(27,6),(26,18),(16,29),(6,18)],'#8f96a3').p([(8,8),(16,6),(24,8),(23,17),(16,25),(9,17)],'#3f6fa3').e(16,14,3.5,3.5,gd))
add('I_HELM',G().e(16,15,10.5,11,'#98a5b5').r(5.5,15,21,9,'#98a5b5').r(8,16,16,3,'#1c1a22').r(15,16,2.2,9,'#6c7787').e(12,9,3,2.4,'#dbe4ee'))
add('I_GLOVES',G().r(5,17,8,10,'#8c5b34').e(9,14,5,6,'#a36d40').e(14,17,2,4,'#a36d40',1,-.5).r(18,14,8,10,'#8c5b34').e(22,11,5,6,'#a36d40').e(27,14,2,4,'#a36d40',1,-.5))
add('I_BOOTS',G().p([(5,5),(13,5),(13,18),(17,23),(17,27),(5,27)],'#6f4528').p([(18,7),(25,7),(25,18),(30,23),(30,27),(18,27)],'#87573a').r(5,5,8,3,'#b98a5a').r(18,7,7,3,'#b98a5a'))
add('I_RING',G().a(16,19,8,0,7,gd,3.4).p([(16,3),(21,8),(16,13),(11,8)],'#5fd0e8').e(14.5,7,1.4,1.4,'#ffffff'))
add('I_AMULET',G().a(16,10,9,.5,2.65,'#cfcfd8',1.8).cv(8,14,5,4,27,4,24,14,'#cfcfd8',1.8).e(16,22,5.5,6.5,gd).e(16,22,3.2,4.2,'#c9405e').e(15,20,1,1.2,'#ffffff'))
add('I_TORCH',G().l([(10,28),(17,15)],wd,4).e(19,10,5.5,7.5,'#f07b22',1,.3).e(19,12,3.2,4.8,'#ffd64f',1,.3))
add('I_LANTERN',G().a(16,8,5,3.1,6.3,'#b8bcc6',2).r(9,8,14,3,'#59606d').r(10,11,12,13,'#ffcf57').e(16,18,3,5,'#fff6cf').r(10,11,1.8,13,'#59606d').r(20.2,11,1.8,13,'#59606d').r(8,24,16,4,'#59606d'))
add('I_OIL',G().r(13,4,6,5,'#8a6a3c').p([(12,9),(20,9),(25,16),(25,28),(7,28),(7,16)],'#a8792e').r(9,18,14,7,'#e9cf8a').e(16,21.5,2,2.8,'#d9691f'))
for i,c in enumerate(['#d23b4e','#3f7de0','#43b45a','#e0b530','#9b55d6','#e07b2f','#4cc6c9','#d9d4e6']):
    add(f'I_POTION{i}',G().r(13,4,6,4,'#a97b4b').r(13,7,6,6,'#cfe3ea').e(16,20,9,9,'#cfe3ea').e(16,21,7.4,7,c).e(12.5,17,1.8,2.6,'#ffffff',.8))
add('I_SCROLL',G().p([(8,6),(24,6),(24,26),(8,26)],'#ecdcae').e(8,6,3,3,'#cdb57c').e(24,6,3,3,'#cdb57c').r(8,3,16,6,'#dcc58c').r(8,23,16,6,'#dcc58c').l([(11,13),(21,13)],'#7a5c33',1.3).l([(11,16.5),(19,16.5)],'#7a5c33',1.3).l([(11,20),(20,20)],'#7a5c33',1.3))
add('I_WAND',G().l([(7,26),(22,10)],'#5a4a78',3.4).l([(9,24),(12,21)],gd,3.6).p([(24,2),(26,7),(31,8),(26,10),(24,15),(22,10),(17,8),(22,7)],'#9ff0ff'))
add('I_FOOD',G().e(16,19,11,8,'#b97a3a').e(16,16.5,10,6,'#d99b52').l([(11,14),(13,18)],'#8f5822',1.4).l([(16,13),(18,17.5)],'#8f5822',1.4).l([(21,14),(22.5,17.5)],'#8f5822',1.4))
g=G()
for x,y in((10,23),(20,24),(15,19),(23,18),(9,17),(17,13)): g.e(x,y,5,3.4,'#b98420').e(x,y-1,4.4,2.8,'#ffd44d')
add('I_GOLD',g)
add('I_GEM',G().p([(8,11),(24,11),(29,16),(16,28),(3,16)],'#3fbf9a').p([(8,11),(24,11),(21,16),(11,16)],'#b7f5df').p([(11,16),(21,16),(16,28)],'#6fdcbb'))
add('I_CHEST',G().r(4,14,24,14,'#7a4a28').e(16,14,12,8,'#935c33').r(4,14,24,2.5,'#c49a3f').r(14,13,4,7,'#e8c14e').r(4,24,24,2,'#523016'))

# ---------- creatures -------------
def human(coat,skin='#e0b18c',hair='#5b3a22',hat=None,wpn=None,cape=None,shield=None,eyes='#151515'):
    g=G()
    if cape: g.p([(10,12),(22,12),(26,28),(6,28)],cape)
    g.r(11,23,4,6,dk(coat,.5)).r(17,23,4,6,dk(coat,.5)).p([(10,13),(22,13),(23,25),(9,25)],coat).r(9.5,20,13,2,dk(coat,.45))
    g.l([(10,15),(7,21)],dk(coat,.15),3.6).l([(22,15),(25,20)],dk(coat,.15),3.6).e(7,22,1.8,1.8,skin).e(25,21,1.8,1.8,skin)
    g.e(16,8.5,5.2,5.6,hair).e(16,9.5,4.4,4.6,skin).e(14.3,9.5,.8,1,eyes).e(17.8,9.5,.8,1,eyes)
    if hat: hat(g)
    if shield: g.e(7,21,4.8,5.6,shield).e(7,21,1.6,1.8,gd)
    if wpn: wpn(g)
    return g
def hood(c): return lambda g:g.p([(9.5,14),(10,6),(16,1.5),(22,6),(22.5,14),(20,9),(16,5.5),(12,9)],c)
def helm(c): return lambda g:g.e(16,6.5,5.8,4.6,c).r(10.2,6.5,11.6,2,dk(c,.25))
def brim(c): return lambda g:g.e(16,6,8.5,2,c).e(16,4,4.6,3.6,c)
def point(c): return lambda g:g.p([(9,7.5),(23,7.5),(18,0.5)],c).l([(9,7.5),(23,7.5)],dk(c,.3),2)
sw=lambda g:g.l([(25,22),(28,7)],st,2.4).l([(23,19.5),(28,20.5)],gd,2)
lamp=lambda g:g.l([(25,29),(26,6)],wd,2).r(23.5,4,5,6,'#ffd35a').r(23,3,6,1.6,'#59606d')
staff=lambda g:g.l([(25,29),(26,7)],'#7c5736',2.2).e(26,5.5,3,3,'#7fe0d2')
dag=lambda g:g.l([(25,21),(28.5,14)],st,2.2)
bow=lambda g:g.cv(24,9,31,14,31,24,24,29,wd,2).l([(24,9),(24,29)],'#e9e2cf',.9)
pick=lambda g:g.l([(24,28),(26,10)],wd,2.2).cv(20,12,24,6,28,7,31,13,'#a5adb9',2.8)
add('P_WARDEN',human('#4a6fa5',hat=helm('#aab6c6'),wpn=sw,shield='#a83b3b'))
add('P_LAMP',human('#e2d5b0',hat=hood('#c9a44a'),wpn=lamp,cape='#b98d34'))
add('P_WITCH',human('#6b4b97',hat=point('#4a2f72'),wpn=staff,cape='#3e2b5c'))
add('P_SNEAK',human('#3d4a45',hat=hood('#2c3632'),wpn=dag,cape='#26302c'))
add('P_FOREST',human('#5c7f3e',hat=brim('#6d4a2b'),wpn=bow,cape='#3d5a2b'))
def rat(c): return G().cv(25,23,31,22,28,13,31,11,'#c98f8f',1.8).e(18,21,9,6,c).e(8.5,20,5,4,c).e(9.5,15,2.4,2.6,lt(c,.2)).e(3.8,20.5,1.2,1,'#e59a9a').eye(7.5,19,'#ff6a5a',1.2).l([(13,26),(12,28)],dk(c),2).l([(22,26),(23,28)],dk(c),2)
def worm(c):
    g=G()
    for i,(x,y) in enumerate(((26,24),(21,25),(16,22),(12,18),(9,13))): g.e(x,y,5,4.6,mix(dk(c,.25),c,i/4)).a(x,y,3.6,.5,2.4,lt(c,.35),1)
    return g.eye(7,12).eye(11,11).l([(7,16),(11,16)],dk(c,.6),1.3)
def wings(c,b,moth):
    g=G()
    if moth: g.e(9,12,8,6.5,c,1,.5).e(23,12,8,6.5,c,1,-.5).e(11,22,5,4.5,dk(c,.2)).e(21,22,5,4.5,dk(c,.2)).e(8,12,2.5,2.5,'#f7c948').e(24,12,2.5,2.5,'#f7c948').e(16,17,2.4,8,b).l([(15,10),(11,3)],b,1.2).l([(17,10),(21,3)],b,1.2)
    else: g.p([(16,14),(9,6),(1,9),(3,20),(7,16),(10,21),(13,17),(16,22),(19,17),(22,21),(25,16),(29,20),(31,9),(23,6)],c).e(16,15,4.4,5.5,b).p([(12.5,12),(12,6),(15.5,10)],b).p([(19.5,12),(20,6),(16.5,10)],b)
    return g.eye(14.4,14,'#ff7a5a',1.2).eye(17.6,14,'#ff7a5a',1.2)
def beetle(c):
    g=G()
    for s in(-1,1):
        for y in(14,19,24): g.l([(16+s*7,y),(16+s*13,y+(y-19)*.5)],dk(c,.5),2)
    return g.e(16,9,5,4,dk(c,.35)).e(16,19,9,10,c).l([(16,10),(16,28)],dk(c,.45),1.4).e(12.5,15,2,4,lt(c,.6),.7,.3).eye(13.7,8).eye(18.3,8).l([(14,6),(11,2)],dk(c,.5),1.5).l([(18,6),(21,2)],dk(c,.5),1.5)
def cap(c): return G().p([(12,17),(20,17),(22,29),(10,29)],'#d8cfb8').e(16,14,12.5,8.5,c).r(3,15,26,3,dk(c,.3)).e(10,11,2.4,2,lt(c,.6)).e(18,9,3,2.2,lt(c,.6)).e(24,13,2,1.6,lt(c,.6)).eye(14,22,'#ffffff',1.4).eye(18.5,22,'#ffffff',1.4)
def slime(c): return G().p([(3,28),(4,19),(9,12),(16,8),(23,12),(28,19),(29,28)],c).e(16,18,11,9.5,c).e(11,15,3,4,lt(c,.6),.8,.5).eye(13,19,'#ffffff',2.2).eye(20,19,'#ffffff',2.2).e(23,25,2,1.6,lt(c,.4)).e(8,25,1.5,1.2,lt(c,.4))
def hound(c,e='#ffb13b'): return G().cv(26,16,31,14,30,8,28,6,c,3).e(18,18,9,5.5,c).l([(12,21),(11,28)],dk(c,.2),3).l([(16,22),(16,28)],dk(c,.35),3).l([(23,21),(24,28)],dk(c,.2),3).e(8.5,12.5,5.5,4.6,c).p([(6,15),(1,16),(5,11)],c).p([(9,9),(11,3),(13,10)],dk(c,.25)).eye(7,11.5,e,1.5).l([(2.5,16),(7,16)],'#f2efe6',1.2)
def spider(c,m):
    g=G()
    for s in(-1,1):
        for a,b in((9,4),(14,11),(19,22),(23,29)): g.l([(16+s*4,17),(16+s*10,a),(16+s*14,b)],dk(c,.25),1.9)
    return g.e(16,21,7.5,7,c).e(16,13,4.6,4,lt(c,.1)).p([(16,17),(19,21),(16,25),(13,21)],m).eye(14.4,12,'#ff5a5a',1.1).eye(17.6,12,'#ff5a5a',1.1)
def bones(cape=None,crown=False):
    b='#e6e0cc'; g=G()
    if cape: g.p([(10,12),(22,12),(27,29),(5,29)],cape)
    g.e(16,8,5.5,5.5,b).r(13,11,6,4,b).e(13.9,8,1.5,1.8,'#1a1118').e(18.1,8,1.5,1.8,'#1a1118').l([(16,15),(16,23)],b,2)
    for y in(17,20): g.l([(11.5,y),(20.5,y)],b,1.7)
    g.l([(16,23),(12,29)],b,2).l([(16,23),(20,29)],b,2).l([(11.5,16),(7,22)],b,2).l([(20.5,16),(25,21)],b,2); sw(g)
    if crown: g.p([(10.5,5),(10,0),(13.5,2.5),(16,0),(18.5,2.5),(22,0),(21.5,5)],gd)
    return g
def wisp(c): return G().e(16,16,13,13,c,.2).e(16,16,9.5,9.5,c,.4).e(16,16,6,6,lt(c,.5)).e(16,16,3,3,'#ffffff').l([(16,28),(18,31)],c,2).e(5,7,1.3,1.3,c).e(27,25,1.3,1.3,c)
def snake(c,m): 
    g=G().cv(25,28,2,31,4,17,16,19,dk(c,.15),6).cv(16,19,30,21,26,9,15,9,c,6)
    for x,y in((9,25),(17,27),(12,19),(22,18),(23,12)): g.e(x,y,1.5,1.5,m)
    return g.e(12,9,5.5,4,c).eye(10.5,8,'#ffe06a',1.4).l([(7,10),(2,11)],'#e0455a',1.3)
def golem(c,e): return G().r(9,21,6,8,dk(c,.25)).r(17,21,6,8,dk(c,.25)).r(7,10,18,13,c).r(2,11,5,13,dk(c,.12)).r(25,11,5,13,dk(c,.12)).r(11,3,10,8,lt(c,.12)).l([(9,13),(14,18),(12,22)],dk(c,.45),1.3).l([(22,11),(19,16)],dk(c,.45),1.3).r(12.5,6,2.5,2,e).r(17,6,2.5,2,e)
def ghost(c): return G().p([(6,29),(6,13),(9,6),(16,3),(23,6),(26,13),(26,29),(22.5,25),(19,29),(16,25),(12.5,29),(9.5,25)],c,.82).e(12.5,12,2.1,3,'#120d1d').e(19.5,12,2.1,3,'#120d1d').e(16,18.5,2,3,'#120d1d').l([(12.5,15),(12,20)],'#8fd8ff',1.2).l([(19.5,15),(20,20)],'#8fd8ff',1.2)
def orb(c,i): 
    g=G()
    for x in(6,11,16,21,26): g.cv(x*.6+6.4,22,x,25,x-2,27,x+1,31,dk(c,.2),2)
    return g.e(16,14,11.5,11,c).e(16,14,8,7.8,'#f4efe2').e(16,14,4.6,4.8,i).e(16,14,1.7,3.8,'#0d0a12').e(14,11.5,1.3,1.3,'#ffffff')
def mimic(): return G().r(4,17,24,12,'#7a4a28').p([(4,13),(6,5),(26,5),(28,13)],'#935c33').r(4,12,24,6,'#3a0f18').p([(5,12),(8,16),(11,12),(14,16),(17,12),(20,16),(23,12),(26,16),(28,12)],'#f3ecd8').cv(16,18,18,24,23,22,24,28,'#d9485f',4).eye(11,8.5,'#ffe06a',1.8).eye(21,8.5,'#ffe06a',1.8).r(4,24,24,2,'#523016')
def drake(c,b,big): 
    g=G().p([(17,14),(20,1),(31,6),(27,9),(29,14),(23,14)],dk(c,.25)).p([(15,14),(11,2),(3,4),(8,9),(7,13)],dk(c,.4))
    g.cv(22,24,31,28,31,19,28,17,c,3.2).e(18,20,8.5,7,c).e(17,22,5,5,b).l([(14,25),(13,29)],dk(c,.2),3).l([(22,25),(23,29)],dk(c,.2),3).cv(13,18,8,17,10,11,9,10,c,5).e(7.5,10.5,5,3.6,c).eye(7.5,9.5,'#ffe06a',1.4).l([(10,7),(14,4)],'#efe6cf',1.8)
    if big: g.l([(8,7),(9,3)],'#efe6cf',1.8).p([(18,13),(20,10),(22,14)],b).p([(22,15),(25,12),(26,17)],b)
    return g
def boss(): 
    g=G().e(16,17,15,14,'#0a0612',.55).p([(4,31),(6,14),(16,5),(26,14),(28,31),(22,27),(16,31),(10,27)],'#150d24').cv(8,12,1,8,2,3,5,1,'#4b3a6b',3).cv(24,12,31,8,30,3,27,1,'#4b3a6b',3).e(16,13,7,7.5,'#231638')
    for x,y in((12.8,12),(19.2,12),(16,8.5)): g.e(x,y,1.9,1.4,'#ff9d2e').e(x,y,.8,1,'#fff3b0')
    return g.l([(12,17),(14,18.5),(16,17),(18,18.5),(20,17)],'#ff9d2e',1.3).l([(5,20),(1,27)],'#4b3a6b',2.4).l([(27,20),(31,27)],'#4b3a6b',2.4).e(16,24,2.8,3.6,'#7a3f12').e(16,24,1.4,2.2,'#ffb84a')
M=[('RAT',rat('#8c7766')),('GRUB',worm('#e3d6b2')),('MOTH',wings('#c9b28a','#6f583c',1)),('BEETLE',beetle('#8fa0ae')),('THIEF',human('#5b4038',hat=hood('#40302a'),wpn=dag,eyes='#ffe06a')),
('BAT',wings('#4a4152','#6a5d75',0)),('GLOOMCAP',cap('#8b4f9e')),('KNOCKER',human('#a0692f',skin='#9aa77f',hair='#d8d2c2',hat=helm('#c78f3a'),wpn=pick)),('LOUSE',beetle('#b7a7a0')),('SLIME',slime('#7fb648')),
('SLAGHOUND',hound('#5c5350')),('SHOTFIRER',human('#8f3f2f',skin='#9aa77f',hair='#d8d2c2',hat=brim('#54402e'),wpn=lambda g:g.e(26,19,3.4,3.4,'#2a2a30').l([(27,16),(29,12)],'#ffb13b',1.6))),
('SPIDER',spider('#6f6a3f','#c9d35e')),('BONES',bones()),('WISP',wisp('#f5d35c')),('ADDER',snake('#5e8f4a','#d9e07a')),('SALTGOLEM',golem('#cfd3d6','#3f9ad6')),('EMBERSLIME',slime('#e0662b')),
('HEXER',human('#3f3657',skin='#b7c4a0',hat=point('#2b2440'),wpn=staff,eyes='#d13b3b')),('MIMIC',mimic()),('FROSTHOUND',hound('#a9d3e6','#3a6fe0')),('DIGGER',human('#5f6b55',skin='#a3b08c',hair='#3b4033',wpn=pick,eyes='#ffffff')),
('ORB',orb('#b0566a','#4fae8d')),('SHADE',ghost('#9fb0d8')),('IRONKNOCKER',human('#6e7b8b',skin='#9aa77f',hat=helm('#8e9aab'),wpn=pick,shield='#5b6572')),('CINDERDRAKE',drake('#c8492f','#f0b04a',0)),
('WIDOW',spider('#2b2430','#d93b4e')),('CAPTAIN',bones('#7a2430',True)),('BASALT',golem('#4a4a57','#ff7a2e')),('STORMWISP',wisp('#6fa8ff')),('DEEPHEXER',human('#7a1f3d',skin='#c9b7d6',hat=hood('#511028'),wpn=staff,cape='#30081a',eyes='#ffb13b')),
('RIMEDRAKE',drake('#5f9fd0','#dff3fb',0)),('EMPTYWARDEN',human('#39404e',skin='#0c0a10',hair='#0c0a10',hat=helm('#525c6e'),wpn=sw,shield='#2a2f3a',cape='#6a2a34',eyes='#7ff0ff')),
('NIGHTADDER',snake('#3c2f63','#c56bff')),('ELDERDRAKE',drake('#8f1f2c','#ff9a3b',1)),('ACOLYTE',human('#1f1830',skin='#d7d0e6',hat=hood('#120c20'),cape='#120c20',eyes='#ff9d2e',wpn=lambda g:g.r(24.5,14,3,8,'#e8e2cf').e(26,12,2,3.4,'#7a5bd0'))),
('PINCH',human('#7a3040',hat=brim('#2b2024'),wpn=dag,cape='#4a1a26')),('GRIST',human('#d0882f',skin='#8c9a6d',hair='#f0ece0',hat=helm('#f0c859'),wpn=pick,cape='#6b3b16')),('NEEDLE',spider('#e8e2ef','#9b2fd0')),('UMMOTH',boss())]
for n,g in M: add('M_'+n,g)
# ---------- effects -------------
add('FX_HIT',G().p([(16,2),(19,11),(29,8),(21,16),(29,25),(19,21),(15,30),(13,21),(3,24),(11,16),(4,7),(13,11)],'#ffdf6b').e(16,16,4,4,'#ffffff'))
for n,c in(('FIRE','#ff7a2e'),('COLD','#8fdcff'),('BOLT','#fff07a'),('MAGIC','#c58bff'),('POISON','#9fd05e')): add('FX_'+n,G().e(16,16,10,10,c,.35).e(16,16,6.5,6.5,c,.8).e(16,16,3.2,3.2,'#ffffff'),0)
add('CURSOR',G().l([(2,9),(2,2),(9,2)],'#ffe27a',2.2).l([(23,2),(30,2),(30,9)],'#ffe27a',2.2).l([(30,23),(30,30),(23,30)],'#ffe27a',2.2).l([(9,30),(2,30),(2,23)],'#ffe27a',2.2))
add('GRAVE',G().r(4,26,24,3,'#4f7a3c').e(16,12,8.5,8.5,'#8f949e').r(7.5,12,17,15,'#8f949e').l([(12,13),(20,13)],'#4c505a',1.8).l([(12,18),(20,18)],'#4c505a',1.8))

rows=(len(T)+COLS-1)//COLS
sheet=Image.new('RGBA',(COLS*S,rows*S),(0,0,0,0))
for i,(n,im) in enumerate(T): sheet.paste(im,((i%COLS)*S,(i//COLS)*S))
sheet.save(ROOT+'/gfx/tiles.png')
a=np.asarray(sheet).astype(float); g=a[...,:3].mean(-1,keepdims=True)
d=(a[...,:3]*.55+g*.45)*.42+np.array([6,8,18]); d=np.dstack([d,a[...,3]])
Image.fromarray(d.clip(0,255).astype(np.uint8),'RGBA').save(ROOT+'/gfx/tiles_dim.png')
with open(ROOT+'/src/tiles.hws','w') as f:
    f.write('; Generated by tools/make_tiles.py - tile numbers inside gfx/tiles.png\n')
    for i,(n,_) in enumerate(T): f.write(f'Const #HD_T_{n} = {i}\n')
# ---------- program icon, 512 x 512 -------------
def icon():
    f=cairo.ImageSurface(cairo.FORMAT_ARGB32,512,512); c=cairo.Context(f); c.scale(16,16)
    def rr(x,y,w,h,r):
        c.new_path()
        for cx,cy,a in((x+w-r,y+r,-1),(x+w-r,y+h-r,0),(x+r,y+h-r,1),(x+r,y+r,2)): c.arc(cx,cy,r,a*math.pi/2,(a+1)*math.pi/2)
        c.close_path()
    def fill(h,a=1): c.set_source_rgba(*rgb(h),a); c.fill()
    rr(.6,.6,30.8,30.8,6); c.clip(); c.paint_with_alpha(0)
    c.rectangle(0,0,32,32); fill('#2a2140')
    R=random.Random(4)
    for row in range(8):
        for i in range(-1,5):
            rr(i*8+(row%2)*4+.25,row*4+.25,7.5,3.5,.6); fill(mix('#3b3058','#4b3e6c',R.random()))
    g=cairo.RadialGradient(16,18,1,16,18,17)
    for p,a in((0,.95),(.35,.5),(1,0)): g.add_color_stop_rgba(p,1,.78,.32,a)
    c.set_source(g); c.paint()
    c.set_line_width(1.5); c.new_path(); c.arc(16,8.6,3.6,math.pi,2*math.pi); c.set_source_rgb(*rgb('#c9ced8')); c.stroke()
    rr(10.2,11,11.6,13.6,.8); fill('#ffcf57')
    for w,h,k in((3.1,5.1,'#f2902c'),(2.1,3.7,'#ffe27a'),(1,2,'#ffffff')):
        c.new_path(); c.move_to(16,18.5-h); c.curve_to(16+w*1.3,18.5-h*.1,16+w,21.8,16,22); c.curve_to(16-w,21.8,16-w*1.3,18.5-h*.1,16,18.5-h); fill(k)
    for x in(10,20.2): rr(x,10.5,1.8,14,.4); fill('#59606d')
    c.move_to(8.6,11.6); c.line_to(12.6,8.2); c.line_to(19.4,8.2); c.line_to(23.4,11.6); c.close_path(); fill('#59606d')
    rr(8,24,16,3.2,.8); fill('#59606d'); rr(8.8,24.5,14.4,.6,.3); fill('#8a92a2')
    a=np.frombuffer(f.get_data(),np.uint8).reshape(512,512,4).astype(float); al=a[...,3:]/255
    col=np.where(al>0,a[...,:3]/np.maximum(al,1e-6),0)[...,::-1]
    return Image.fromarray(np.dstack([col.clip(0,255),a[...,3]]).round().astype(np.uint8),'RGBA')
ic=icon()
os.makedirs(ROOT+'/snap/gui',exist_ok=True)
ic.save(ROOT+'/snap/gui/hollydelve.png'); ic.resize((256,256),Image.LANCZOS).save(ROOT+'/gfx/icon.png')
print(len(T),'tiles')
