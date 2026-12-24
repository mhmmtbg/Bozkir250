"""Yazi tipi ve ikonlari 4 bit alfa dizilerine cevirir (assets.h)."""
from PIL import Image,ImageDraw,ImageFont
import subprocess,io,sys
FN='/usr/share/fonts/opentype/inter/Inter-%s.otf'
F=[('F96','SemiBold',104,'0123456789-'),('F48','SemiBold',50,'0123456789N-'),('F20','SemiBold',21,None),('F14','Medium',15,None)]
CH=''.join(chr(c) for c in range(32,127))+'çğıöşüÇĞİÖŞÜ°'
o=['/* make_assets.py uretir, elle degistirme */','#pragma once','#include <stdint.h>','typedef struct{uint16_t cp;uint8_t w,h;int8_t x,y;uint8_t adv;uint32_t off;}glyph_t;','typedef struct{const glyph_t*g;const uint8_t*d;uint8_t n,line,asc;}font_t;','typedef struct{uint8_t w,h;const uint8_t*d;}icon_t;']
def pack(px):
    b=[min(15,(v+8)//17) for v in px];b+= [0]*(len(b)%2);return [b[i]<<4|b[i+1] for i in range(0,len(b),2)]
def arr(n,d):return f'static const uint8_t {n}[]={{'+','.join(map(str,d))+'};'
for n,w,s,ch in F:
    f=ImageFont.truetype(FN%w,s);f.set_variation_by_axes if 0 else None;asc,de=f.getmetrics();G=[];D=[]
    mono=max(f.getlength(c) for c in '0123456789')
    for c in ch or CH:
        x0,y0,x1,y1=f.getbbox(c);W,H=max(0,x1-x0),max(0,y1-y0);off=len(D);adv=mono if c.isdigit() else f.getlength(c);dx=x0+((adv-f.getlength(c))/2 if c.isdigit() else 0)
        if W and H:
            im=Image.new('L',(W,H));ImageDraw.Draw(im).text((-x0,-y0),c,font=f,fill=255);D+=pack(list(im.getdata()))
        G.append(f'{{{ord(c)},{W},{H},{round(dx)},{y0},{round(adv)},{off}}}')
    o+=[arr(n+'_d',D),f'static const glyph_t {n}_g[]={{'+','.join(G)+'};',f'static const font_t {n}={{{n}_g,{n}_d,{len(G)},{asc+de},{asc}}};']
S='fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
I={'IC_LEFT':'<path fill="#fff" d="M2 14 14 3v6h12v10H14v6z"/>','IC_RIGHT':'<path fill="#fff" d="M26 14 14 3v6H2v10h12v6z"/>',
'IC_HIGH':f'<path {S} d="M15 5c7 0 11 4 11 9s-4 9-11 9c-2-5-2-13 0-18zM10 6H2M9 11H2M9 17H2M10 22H2"/>',
'IC_OIL':f'<path {S} d="M4 12h12l3 3 7-4-7 11H7l-3-6zM8 12V8h5v4M2 10l2 4"/><circle cx="26" cy="17" r="1.6" fill="#fff"/>',
'IC_ENG':f'<path {S} d="M6 10h4V7h8v3h4l3 3v3h2v5h-2v2h-7l-3-3H6zM3 11v8M12 4h4"/>',
'IC_TEMP':f'<path {S} d="M12 16V5a2.5 2.5 0 0 1 5 0v11a4.5 4.5 0 1 1-5 0zM20 7h4M20 11h4M2 24c3-2 4 2 7 0M20 24c3-2 4 2 6 0"/>',
'IC_BAT':f'<path {S} d="M3 9h22v13H3zM7 9V6h4v3M17 9V6h4v3M7 15.500h4M17 15.500h4M19 13.500v4"/>',
'IC_FUEL':f'<path {S} d="M5 25V5h11v20M3 25h15M8 9h5v5H8zM16 14h3v7a2 2 0 0 0 4 0v-9l-4-4"/>',
'IC_STAND':f'<path {S} d="M14 4v11L7 24M4 24h7M14 15h8M10 4h8"/>'}
for k,b in I.items():
    r=subprocess.run(['rsvg-convert','-w','28','-h','28'],input=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28">{b}</svg>'.encode(),capture_output=True).stdout
    a=Image.open(io.BytesIO(r)).split()[-1];o+=[arr(k+'_d',pack(list(a.getdata()))),f'static const icon_t {k}={{28,28,{k}_d}};']
open('core/assets.h','w').write('\n'.join(o)+'\n')
