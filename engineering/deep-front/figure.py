"""Draw two scaled STEP sections. Each panel uses its own mm scale."""
import os
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont


def draw(case, output):
    k = 2
    ink, paper, white, red = "#233136","#f5f4ef","#ffffff","#ce3d20"
    canvas = Image.new("RGB",(1440*k,740*k),paper)
    pen = ImageDraw.Draw(canvas)
    fonts = Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"

    def txt(x,y,words,size=20,c=ink,mid=False,font="segoeuib"):
        file = fonts/(font+".ttf")
        face = ImageFont.truetype(str(file) if file.exists() else "DejaVuSans.ttf",size*k)
        pen.text((x*k,y*k),words,font=face,fill=c,anchor="mm" if mid else "lm")

    def line(x,y,u,v,c=ink,width=2):
        pen.line((x*k,y*k,u*k,v*k),fill=c,width=width*k)

    line(40,22,1400,22,ink,5)
    txt(40,58,"ACS   /   F1     +     FASCIA STUDY",21,red,font="consolab")
    txt(930,58,"36 mm projection    /    40 mm pitch",21,ink,font="consola")
    txt(40,106,"Behind the display",46)
    txt(40,168,"01    Side section   ·   front to the left",24)
    txt(738,168,"02    From above   ·   front at the bottom",24)
    colors = {"shell":ink,"skin":"#586a72","pack":"#f2b442","floor":"#eb4626",
              "board":"#116c64","wire":"#7752c5"}
    for side,left,unit,ox,oy in [("section",40,7.8,338,365),("plan",738,6,-44,248)]:
        panel = Image.new("RGB",(662*k,450*k),"#e1e8e7")
        dg = ImageDraw.Draw(panel)
        for name,color in colors.items():
            for contour in case[side].get(name,"").split(" Z"):
                pts = [((ox+unit*float(u))*k,(oy-unit*float(v))*k) for u,v in
                       re.findall(r"[ML](-?[0-9.]+),(-?[0-9.]+)",contour)]
                if pts:
                    dg.polygon(pts,fill=color)
        canvas.paste(panel,(left*k,196*k))
    txt(401,260,"FASCIA",14,white,True,"consolab")
    txt(635,265,"ROOF",16,white,True,"consolab")
    txt(573,384,"Board envelope",23,white,True)
    txt(573,418,"210 × 180 × 20 mm",18,white,True,"consola")
    txt(565,535,"216 mm floor",17,white,True,"consolab")
    txt(68,329,"Display",20)
    line(99,346,99,369)
    line(99,369,254,369)
    txt(346,360,"Cable",18,ink,True)
    line(346,375,346,434)
    txt(165,506,"Grip",18,red)
    line(208,507,303,533,red)
    txt(194,606,"13.44 mm between the display and board at Z = 31.2",17)
    txt(986,292,"Board envelope",24,white,True)
    txt(986,327,"8 mm side lane",17,white,True,"consola")
    line(1088,327,1255,327,white)
    txt(983,467,"Ø6 mm cable gauge",18,white,True,"consolab")
    txt(961,563,"10 mm display",19,ink,True)
    txt(1041,506,"10 mm radius",17)
    line(1166,503,1235,465)
    txt(739,678,"The 8 mm side lane leaves 1 mm each side of the cable gauge.",19)
    txt(40,678,"The ribbed grip sits below the wire and display.",19)
    txt(40,713,"CAD sections    /    X = 0 and Z = 16 mm    /    Trial envelopes only. Plug access and cable movement still need testing.",17,ink,font="segoeui")
    canvas.resize((1440,740),Image.Resampling.LANCZOS).save(output)
