"""Plot the computed centre sections on linear millimetre axes."""
from pathlib import Path
import os
import re

from PIL import Image, ImageDraw, ImageFont


def plot(section, output):
    k = 2
    ink, red, paper, white = "#253339","#ce3922","#f6f5ef","#ffffff"
    fontdir = Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"
    canvas = Image.new("RGB",(1440*k,754*k),paper)
    pen = ImageDraw.Draw(canvas)

    def text(x,y,words,size=20,color=ink,mid=False,font="segoeuib"):
        face = fontdir/(font+".ttf")
        f = ImageFont.truetype(str(face) if face.exists() else "DejaVuSans.ttf",size*k)
        pen.text((x*k,y*k),words,font=f,fill=color,anchor="mm" if mid else "lm")

    def line(x,y,u,v,color=ink,width=2):
        pen.line((x*k,y*k,u*k,v*k),fill=color,width=k*width)

    line(44,22,1396,22,ink,5)
    text(44,57,"ACS    /    F1      +      LONG FLOOR    01",20,red,font="consolab")
    text(1052,57,"40 mm pitch    /    X = 0 section",19,ink,font="consola")
    text(44,102,"The grip inside the fascia",42)
    for index,x0 in enumerate((44,732)):
        text(x0,164,["01    Fascia seated","02    Fascia removed"][index],25)
        pen.rectangle((x0*k,196*k,(x0+664)*k,631*k),fill="#e4e9e7")
        def X(y):
            return x0+224+8*y
        def Y(z):
            return 553-8*z
        for i in range(0,41,10):
            line(x0,Y(i),x0+664,Y(i),"#cbd6d2",1)
        # Show the wall edge in projection behind the centre cut.
        for i in range(20):
            line(X(i*1.1),Y(i*2),X(i*1.1+.55),Y(i*2+1),"#859493",2)
        colours = {"lower":"#a1b1b4","shell":ink,"floor":"#f04b2b","board":"#126d66"}
        if index:
            colours["finger"]="#b2c9ed"
        else:
            colours.update(fascia="#586a73",display="#f2b03a")
        # Clip the projection to the panel without moving its off-screen vertices.
        layer = Image.new("RGBA",(664*k,435*k))
        shapes = ImageDraw.Draw(layer)
        for name,colour in colours.items():
            for contour in section[name].split(" Z"):
                pts = [((X(float(y))-x0)*k,(Y(float(z))-196)*k)
                       for y,z in re.findall(r"[ML](-?[0-9.]+),(-?[0-9.]+)",contour)]
                if not pts:
                    continue
                shapes.polygon(pts,fill=colour,outline=ink if name=="finger" else colour,width=k)
        canvas.paste(layer,(x0*k,196*k),layer)
        text(X(38.5),Y(38),"ROOF",17,white,True,"consolab")
        text(X(31),Y(22.4),"Board envelope",24,white,True)
        text(X(31),Y(18.3),"210 × 180 × 20 mm",18,white,True,"consola")
        text(X(33),Y(3.4),"216 mm deck",16,white,True,"consolab")
        if index:
            text(X(-2.85),Y(16.5),"Ø18 mm",22,ink,True,"consolab")
            text(X(-2.85),Y(13),"gauge",17,ink,True)
            line(X(-14),Y(4),X(-24),Y(4),red,3)
            for dz in (-1,1):
                line(X(-24),Y(4),X(-22),Y(4+dz),red,3)
            text(X(-19),Y(7),"PULL",17,red,True,"consolab")
        else:
            text(X(-26),Y(36),"6 mm display",19)
            line(X(-20),Y(33),X(-16),Y(28))
            line(X(-16),Y(28),X(.78),Y(28))
            text(X(-26),Y(13),"Grip",18,red)
            line(X(-23),Y(11),X(-10),Y(4),red)
        line(X(-12),Y(-3.5),X(22),Y(-3.5))
        for y in (-12,22):
            line(X(y),Y(-1.8),X(y),Y(-4.4))
        pen.rectangle((X(-7)*k,Y(-5)*k,X(17)*k,Y(-8)*k),fill="#e4e9e7")
        text(X(5),Y(-6.5),"34 mm to roof edge",18,ink,True,"consolab")
    text(44,669,"The grip sits 12 mm forward of the shell foot.",21)
    text(732,669,"The finger approaches from the front, over the ribs.",21)
    text(44,717,"Reference geometry    /    Front to the left    /    The dashed line projects the side wall. The lower fascia remains in place.",18,ink,font="segoeui")
    canvas.resize((1440,754),Image.Resampling.LANCZOS).save(output)
