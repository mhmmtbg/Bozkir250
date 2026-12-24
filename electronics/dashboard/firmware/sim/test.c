#include "../core/dash.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
static uint16_t fb[LCD_W*LCD_H];static int ok,bad;
#define CHECK(c) do{if(c)ok++;else{bad++;printf("HATA satir %d: %s\n",__LINE__,#c);}}while(0)
static void ppm(const char*n){FILE*f=fopen(n,"wb");fprintf(f,"P6 %d %d 255\n",LCD_W,LCD_H);for(int i=0;i<LCD_W*LCD_H;i++){uint16_t c=fb[i];uint8_t q[3]={(c>>11)*255/31,(c>>5&63)*255/63,(c&31)*255/31};fwrite(q,1,3,f);}fclose(f);}
static void ecu(dash_t*d,float rpm,int temp,int gear,int fl,uint32_t t){uint16_t r=rpm*4;uint8_t b[8]={r,r>>8,40,temp+40,gear,fl};dash_can(d,0x100,b,8,t);}
static uint32_t T;static double pul;static void run(dash_t*d,int ms,float kmh,float rpm,int temp,int gear,int fl,uint8_t in,float ohm,float v,int lux){for(int i=0;i<ms;i+=5){T+=5;double hz=kmh/3.6/(2.18/6);pul+=hz*.005;ecu(d,rpm,temp,gear,fl,T);dash_inputs(d,in);dash_wheel(d,(uint32_t)pul,hz>0?1e6/hz:0,T);dash_analog(d,ohm,v,lux);dash_tick(d,T);}}
int main(void){dash_t d;dash_init(&d,0,0);
  run(&d,3000,0,0,20,0,0,IN_OIL|IN_NEUTRAL,30,12.6f,5000);CHECK(d.warn&W_OIL);CHECK(d.speed==0);dash_draw(&d,fb);ppm("s_kontak.ppm");
  run(&d,4000,0,1500,60,0,0,IN_NEUTRAL,30,14.1f,5000);CHECK(!(d.warn&W_OIL));
  uint32_t o=d.st.odo_m;run(&d,60000,90,6200,88,5,0,IN_RIGHT,30,14.2f,5000);CHECK(fabsf(d.speed-90)<.5f);CHECK(abs((int)(d.st.odo_m-o)-1500)<=3);CHECK(d.warn==0);CHECK(fabsf(d.fuel-.667f)<.02f);d.hour=16;d.min=42;dash_draw(&d,fb);ppm("s_surus.ppm");
  run(&d,3000,90,6200,88,0,0,0,30,14.2f,60);CHECK(d.night);d.st.odo_m=1284000;dash_draw(&d,fb);ppm("s_gece.ppm");
  /* orandan vites: 90 km/h, 6200 d/d */ {float w=90/3.6f/(2*3.14159f*.315f)*60;run(&d,2000,90,w*3.04f*2.857f*1.032f,88,0,0,0,30,14.2f,60);dash_draw(&d,fb);}
  run(&d,4000,60,7000,118,4,1,IN_HIGH,80,13.9f,60);CHECK(d.warn&W_TEMP);CHECK(d.warn&W_MIL);dash_draw(&d,fb);ppm("s_hararet.ppm");
  run(&d,4000,60,5000,90,4,0,IN_OIL,30,13.9f,60);CHECK(d.warn&W_OIL);
  run(&d,2000,0,1500,90,0,0,IN_STAND,30,13.9f,60);CHECK(d.warn&W_STAND);CHECK(d.speed==0);
  /* dugme */ d.st.page=0;run(&d,200,0,0,60,0,0,IN_BTNA,30,12.8f,60);run(&d,100,0,0,60,0,0,0,30,12.8f,60);CHECK(d.st.page==1);run(&d,1500,0,0,60,0,0,IN_BTNA,30,12.8f,60);run(&d,100,0,0,60,0,0,0,30,12.8f,60);CHECK(d.st.page==1&&d.st.trip_a_m==0);
  /* CAN kopmasi */ for(int i=0;i<2000;i+=5){T+=5;dash_tick(&d,T);}CHECK(d.warn&W_CAN);CHECK(d.rpm==0);
  /* parazit: tek ornek */ uint8_t a=d.inputs;dash_inputs(&d,a^IN_LEFT);dash_inputs(&d,a);CHECK(d.inputs==a);
  /* kalici veri */ dash_store_t s=d.st;dash_seal(&s);CHECK(dash_store_ok(&s));s.odo_m^=1;CHECK(!dash_store_ok(&s));dash_t e;dash_init(&e,&s,0);CHECK(e.st.odo_m==0);
  /* 32 bit ms tasmasi */ dash_init(&e,0,0xFFFFF000u);T=0xFFFFF000u;pul=0;run(&e,8000,50,5000,80,3,0,0,30,14,5000);CHECK(fabsf(e.speed-50)<.5f);CHECK(e.warn==0);
  /* vites orani dogrulama */ printf("gecti %d, kaldi %d\n",ok,bad);return bad;}
