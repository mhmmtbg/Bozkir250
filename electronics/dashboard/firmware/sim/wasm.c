/* Goruntuleyicideki canli gosterge: ayni cekirdek, WASM. */
#include "../core/dash.h"
#define X __attribute__((visibility("default")))
void*memset(void*p,int c,unsigned long n){uint8_t*q=p;while(n--)*q++=c;return p;}
void*memcpy(void*d,const void*s,unsigned long n){uint8_t*a=d;const uint8_t*b=s;while(n--)*a++=*b++;return d;}
static dash_t d;static uint16_t fb[LCD_W*LCD_H];static uint32_t rgba[LCD_W*LCD_H],T;static float pul;
X uint32_t*init(void){dash_init(&d,0,0);T=0;pul=0;d.st.odo_m=1284300;d.st.trip_a_m=86400;d.hour=16;d.min=42;return rgba;}
X void step(int ms,float kmh,float rpm,int temp,int gear,int in,float fuel,int lux){for(int i=0;i<ms;i+=5){T+=5;float hz=kmh/3.6f/(2.18f/6);pul+=hz*.005f;uint16_t r=(uint16_t)(rpm*4);uint8_t b[8]={(uint8_t)r,(uint8_t)(r>>8),40,(uint8_t)(temp+40),(uint8_t)gear,0};dash_can(&d,0x100,b,8,T);dash_inputs(&d,(uint8_t)in);dash_wheel(&d,(uint32_t)pul,hz>0?(uint32_t)(1e6f/hz):0,T);dash_analog(&d,(1-fuel)*90,rpm>900?14.2f:12.7f,(uint16_t)lux);dash_tick(&d,T);}}
X void draw(void){dash_draw(&d,fb);for(int i=0;i<LCD_W*LCD_H;i++){uint16_t c=fb[i];rgba[i]=0xFF000000u|(uint32_t)((c&31)*255/31)<<16|(uint32_t)((c>>5&63)*255/63)<<8|(uint32_t)((c>>11)*255/31);}}
