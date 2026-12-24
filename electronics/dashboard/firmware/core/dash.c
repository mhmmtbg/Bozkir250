#include "dash.h"
#include "assets.h"
/* ---- arac sabitleri ---- */
#define PULSE_PER_REV 6          /* on disk civatasi */
#define WHEEL_MM 2180            /* 3.00-21 yuk altinda cevre */
#define RPM_MAX 11000
#define RPM_RED 9500
#define RPM_SHIFT 9000
#define TEMP_WARN 112.f
#define BAT_WARN 12.0f
#define FUEL_WARN .18f
#define OIL_DELAY 3000
#define CAN_TIMEOUT 500
#define MAGIC 0x425A4B31u
static float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
/* ---- kalici veri ---- */
static uint32_t crc32(const uint8_t*p,int n){uint32_t c=~0u;while(n--){c^=*p++;for(int i=0;i<8;i++)c=c>>1^(0xEDB88320u&-(c&1));}return~c;}
void dash_seal(dash_store_t*s){s->magic=MAGIC;s->crc=crc32((const uint8_t*)s,(int)((uint8_t*)&s->crc-(uint8_t*)s));}
bool dash_store_ok(const dash_store_t*s){return s->magic==MAGIC&&s->crc==crc32((const uint8_t*)s,(int)((const uint8_t*)&s->crc-(const uint8_t*)s));}
void dash_init(dash_t*d,const dash_store_t*s,uint32_t now){uint8_t*p=(uint8_t*)d;for(unsigned i=0;i<sizeof*d;i++)p[i]=0;if(s&&dash_store_ok(s))d->st=*s;else{d->st.bright=0;d->st.theme=0;dash_seal(&d->st);}d->now=d->boot=d->clk_ms=now;d->batt_v=12.6f;d->fuel=.5f;d->temp_c=20;d->lux=2000;d->t_can=now-CAN_TIMEOUT-1;}
/* ---- CAN ---- */
void dash_can(dash_t*d,uint32_t id,const uint8_t*b,uint8_t n,uint32_t now){
  if(id==0x100&&n>=6){float r=(b[0]|b[1]<<8)*.25f;if(!d->have_can)d->rpm=r;d->rpm+=(r-d->rpm)*.35f;d->throttle=b[2];float t=b[3]-40.f;d->temp_c=d->have_can?d->temp_c+(t-d->temp_c)*.1f:t;d->gear=b[4]<=6?b[4]:0;d->flags=b[5];d->t_can=now;d->have_can=true;}
  else if(id==0x101&&n>=3){d->ambient=(int8_t)b[2];}
  else if(id==0x102&&n>=2&&b[0]<24&&b[1]<60){d->hour=b[0];d->min=b[1];d->clk_ms=now;}}
/* ---- girisler: 4 ornek (20 ms) kararlilik ---- */
void dash_inputs(dash_t*d,uint8_t raw){for(int i=0;i<8;i++){uint8_t m=1<<i;if((raw^d->inputs)&m){if(++d->db_cnt[i]>=4){d->inputs^=m;d->db_cnt[i]=0;}}else d->db_cnt[i]=0;}}
void dash_wheel(dash_t*d,uint32_t pulses,uint32_t us,uint32_t now){uint32_t dp=pulses-d->pulses;if(dp>400)dp=0; /* sayac sifirlanmasi */
  if(dp){d->pulses=pulses;d->t_pulse=now;if(us>800){float v=(WHEEL_MM/(float)PULSE_PER_REV)*3600.f/us;if(v<220)d->speed+=(v-d->speed)*.4f;}
    d->dist_frac+=dp*(WHEEL_MM/1000.f/PULSE_PER_REV);uint32_t m=(uint32_t)d->dist_frac;if(m){d->dist_frac-=m;d->st.odo_m+=m;d->st.trip_a_m+=m;d->st.trip_b_m+=m;d->dirty=true;}}
  else{d->pulses=pulses;if(now-d->t_pulse>700)d->speed=0;}}
void dash_analog(dash_t*d,float ohm,float v,uint16_t lux){ /* samandira 0 ohm dolu, 90 ohm bos; calkalanma icin yavas suzgec */
  if(ohm>=0&&ohm<120)d->fuel+=(clampf(1-ohm/90.f,0,1)-d->fuel)*(d->now-d->boot<2000?.3f:.004f);d->batt_v+=(v-d->batt_v)*.1f;d->lux=(uint16_t)(d->lux+((int)lux-(int)d->lux)/8);}
static uint8_t calc_gear(const dash_t*d){ /* ECU vites bilgisi yoksa orandan */
  static const float k[6]={3.200f,2.316f,1.625f,1.250f,1.032f,.853f};if(d->inputs&IN_NEUTRAL)return 0;if(d->gear)return d->gear;if(d->speed<8||d->rpm<1500)return 255;
  float tot=d->rpm/(d->speed/3.6f/(2*3.14159f*.315f)*60.f)/(3.04f*2.857f),e=.09f;uint8_t g=255;for(int i=0;i<6;i++){float x=tot/k[i]-1;if(x<0)x=-x;if(x<e){e=x;g=i+1;}}return g;}
void dash_tick(dash_t*d,uint32_t now){uint32_t dt=now-d->now;d->now=now;
  if(now-d->t_can>CAN_TIMEOUT){d->have_can=false;d->rpm*=.8f;if(d->rpm<30)d->rpm=0;}
  bool run=d->rpm>900;uint8_t w=0;
  if(!run)d->t_oil=now;if((d->inputs&IN_OIL)&&(!run||now-d->t_oil>OIL_DELAY))w|=W_OIL; /* kontak acik lamba testi dahil */
  if(d->have_can&&d->temp_c>((d->warn&W_TEMP)?TEMP_WARN-4:TEMP_WARN))w|=W_TEMP;
  if(d->batt_v<((d->warn&W_BAT)?BAT_WARN+.3f:BAT_WARN)||d->batt_v>15.2f)w|=W_BAT;
  if(d->fuel<((d->warn&W_FUEL)?FUEL_WARN+.04f:FUEL_WARN))w|=W_FUEL;
  if(d->flags&1)w|=W_MIL;if(!d->have_can&&now-d->boot>2500)w|=W_CAN;if((d->inputs&IN_STAND)&&(run||d->speed>3))w|=W_STAND;d->warn=w;
  if(d->night?d->lux>400:d->lux<150)d->night=!d->night;
  if(run&&(d->t_acc+=dt)>=1000){d->t_acc-=1000;d->st.run_s++;}
  while(now-d->clk_ms>=60000){d->clk_ms+=60000;if(++d->min==60){d->min=0;d->hour=(d->hour+1)%24;}}
  d->moving=d->speed>5;
  /* A kisa: sayfa, A uzun: yol sifirla (duruyorken veya yol sayfasinda). B kisa: parlaklik, B uzun: tema */
  if(d->inputs&IN_BTNA){if(!d->a_down)d->a_down=now|1;else if(!d->a_long&&now-d->a_down>1200){d->a_long=true;if(d->st.page==1)d->st.trip_a_m=0;if(d->st.page==2)d->st.trip_b_m=0;d->dirty=true;}}
  else{if(d->a_down&&!d->a_long&&now-d->a_down>30){d->st.page=(d->st.page+1)%4;d->dirty=true;}d->a_down=0;d->a_long=false;}
  if(d->inputs&IN_BTNB){if(!d->b_down)d->b_down=now|1;else if(!d->b_long&&now-d->b_down>1200){d->b_long=true;if(!d->moving){d->st.theme=(d->st.theme+1)%3;d->dirty=true;}}}
  else{if(d->b_down&&!d->b_long&&now-d->b_down>30){d->st.bright=(d->st.bright+1)%4;d->dirty=true;}d->b_down=0;d->b_long=false;}}
uint8_t dash_backlight(const dash_t*d){static const uint8_t m[4]={0,60,140,255};if(d->st.bright)return m[d->st.bright];return d->lux<20?24:d->lux<150?60:d->lux<2000?150:255;}
uint8_t dash_tx(const dash_t*d,uint8_t b[8]){uint16_t v=(uint16_t)(d->speed*100);b[0]=v;b[1]=v>>8;b[2]=(uint8_t)(d->fuel*200);b[3]=d->inputs;b[4]=d->warn;b[5]=(uint8_t)(d->batt_v*10);b[6]=0;b[7]=1;return 8;}
/* ---- cizim ---- */
typedef uint16_t px;typedef struct{px bg,fg,dim,line,acc,red,amb,grn,blu,on;}pal;
#define C(h) (px)(((h)>>8&0xF800)|((h)>>5&0x07E0)|((h)>>3&0x001F))
static const pal NIGHT={C(0x0A0E0F),C(0xF2F5F4),C(0x8B9798),C(0x2A3335),C(0x3FA5AC),C(0xFF4433),C(0xFFB020),C(0x2FD06A),C(0x4A8CFF),C(0x0A0E0F)},DAY={C(0xF4F5F2),C(0x0E1314),C(0x576264),C(0xC4CAC8),C(0x0E5F66),C(0xD01F10),C(0xB86200),C(0x0B8A3E),C(0x1450D0),C(0xFFFFFF)};
static px*FB;
static px mix(px b,px f,int a){int r=(b>>11)+((((f>>11)-(b>>11))*a)/15),g=(b>>5&63)+((((f>>5&63)-(b>>5&63))*a)/15),c=(b&31)+((((f&31)-(b&31))*a)/15);return r<<11|g<<5|c;}
static void rect(int x,int y,int w,int h,px c){if(x<0){w+=x;x=0;}if(y<0){h+=y;y=0;}if(x+w>LCD_W)w=LCD_W-x;if(y+h>LCD_H)h=LCD_H-y;for(int j=0;j<h;j++){px*p=FB+(y+j)*LCD_W+x;for(int i=0;i<w;i++)p[i]=c;}}
static void blit(int x,int y,int w,int h,const uint8_t*d,px c){for(int j=0,k=0;j<h;j++)for(int i=0;i<w;i++,k++){int a=k&1?d[k>>1]&15:d[k>>1]>>4;if(a&&x+i>=0&&x+i<LCD_W&&y+j>=0&&y+j<LCD_H){px*p=FB+(y+j)*LCD_W+x+i;*p=a==15?c:mix(*p,c,a);}}}
static uint32_t utf(const char**s){const uint8_t*p=(const uint8_t*)*s;if(*p<128){*s+=1;return*p;}*s+=2;return(p[0]&31)<<6|(p[1]&63);}
static const glyph_t*gl(const font_t*f,uint32_t c){for(int i=0;i<f->n;i++)if(f->g[i].cp==c)return f->g+i;return 0;}
static int tw(const font_t*f,const char*s){int w=0;while(*s){const glyph_t*g=gl(f,utf(&s));if(g)w+=g->adv;}return w;}
static void text(const font_t*f,int x,int y,const char*s,px c,int al){if(al)x-=al==1?tw(f,s)/2:tw(f,s);while(*s){const glyph_t*g=gl(f,utf(&s));if(!g)continue;blit(x+g->x,y+g->y,g->w,g->h,f->d+g->off,c);x+=g->adv;}}
static char*num(char*b,uint32_t v,int dec,int pad){char t[12];int n=0;do{t[n++]='0'+v%10;v/=10;if(dec&&n==dec)t[n++]=',';}while(v||n<=(dec?dec+1:0)||n<pad);while(n)*b++=t[--n];*b=0;return b;}
static void bar(int x,int y,int w,float v,px c,px bg,int n){for(int i=0;i<n;i++){int x0=x+i*(w+2)/n;rect(x0,y,(w+2)/n-2,9,v*n>i+.05f?c:bg);}}
void dash_draw(const dash_t*d,uint16_t*fb){FB=fb;const pal*p=d->st.theme==1?&DAY:d->st.theme==2?&NIGHT:d->night?&NIGHT:&DAY;char b[32],*e;bool boot=d->now-d->boot<1500,bl=(d->now/250)&1;rect(0,0,LCD_W,LCD_H,p->bg);
  /* devir cubugu */
  float r=boot?RPM_MAX*clampf((d->now-d->boot)/750.f,0,2):d->rpm;if(boot&&r>RPM_MAX)r=2*RPM_MAX-r;bool sh=d->rpm>RPM_SHIFT&&!boot;const int X=16,W=448,N=56;
  for(int i=0;i<N;i++){float q=(i+.5f)*RPM_MAX/N;int h=18+(i*i*16)/(N*N);px c=r>=q?(q>=RPM_RED?p->red:sh?(bl?p->amb:p->fg):p->acc):p->line;if(r<q&&q>=RPM_RED)c=mix(p->bg,p->red,5);rect(X+i*W/N,46-h,W/N-2,h,c);}
  for(int i=0;i<=11;i++){num(b,i,0,1);text(&F14,X+i*W/11-(i==11?4:0),49,b,i*1000>=RPM_RED?p->red:p->dim,i==0?0:i==11?2:1);}
  /* hiz */
  uint32_t v=(uint32_t)(d->speed*(d->st.mph?.621371f:1.f)+.5f);num(b,boot?0:v,0,1);text(&F96,268,66,b,p->fg,2);text(&F20,276,140,d->st.mph?"mph":"km/h",p->dim,0);
  /* vites */
  uint8_t g=calc_gear(d);rect(360,76,104,92,p->line);rect(362,78,100,88,p->bg);if(g==0)text(&F48,412,86,"N",p->grn,1);else if(g==255)text(&F48,412,86,"-",p->dim,1);else{num(b,g,0,1);text(&F48,412,86,b,p->fg,1);}text(&F14,412,144,"Vites",p->dim,1);
  /* sol: ikaz lambalari */
  struct{const icon_t*i;bool on;px c;}T[]={{&IC_OIL,d->warn&W_OIL,p->red},{&IC_TEMP,d->warn&W_TEMP,p->red},{&IC_BAT,d->warn&W_BAT,p->red},{&IC_ENG,d->warn&W_MIL,p->amb},{&IC_FUEL,d->warn&W_FUEL,p->amb},{&IC_STAND,d->warn&W_STAND,p->red}};
  for(int i=0;i<6;i++){bool on=boot||T[i].on;blit(16+(i%2)*36,74+(i/2)*33,28,28,T[i].i->d,on?T[i].c:p->line);}
  bool f=bl||boot;blit(300,84,28,28,IC_HIGH.d,boot||(d->inputs&IN_HIGH)?p->blu:p->line);
  blit(16,184,28,28,IC_LEFT.d,boot||((d->inputs&IN_LEFT)&&f)?p->grn:p->line);blit(436,184,28,28,IC_RIGHT.d,boot||((d->inputs&IN_RIGHT)&&f)?p->grn:p->line);
  /* orta satir: uyari metni ya da bilgi sayfasi */
  const char*m=0;px mc=p->red;if(d->warn&W_OIL&&d->rpm>900)m="YAĞ BASINCI DÜŞÜK. DUR.";else if(d->warn&W_TEMP)m="HARARET YÜKSEK. DUR.";else if(d->warn&W_STAND)m="YAN AYAK AÇIK";else if(d->warn&W_CAN)m="MOTOR VERİSİ YOK";else if(d->warn&W_BAT)m=d->batt_v>15?"ŞARJ VOLTAJI YÜKSEK":"AKÜ VOLTAJI DÜŞÜK";else if(d->warn&W_FUEL&&bl==0&&0)m="";
  if(m&&!boot){rect(56,182,368,32,mc);text(&F20,240,185,m,p->on,1);}
  else{const char*k;switch(d->st.page){case 0:k="Toplam";e=num(b,d->st.odo_m/1000,0,1);break;case 1:k="Yol A";e=num(b,d->st.trip_a_m/100,1,3);break;case 2:k="Yol B";e=num(b,d->st.trip_b_m/100,1,3);break;default:k="Çalışma";e=num(b,d->st.run_s/360,1,3);}
    const char*u=d->st.page==3?" sa":" km";while((*e++=*u++));text(&F14,64,190,k,p->dim,0);text(&F20,416,185,b,p->fg,2);}
  rect(16,220,448,1,p->line);
  /* alt: yakit, hararet, aku, saat */
  text(&F14,16,226,"Yakıt",p->dim,0);bar(16,250,128,d->fuel,d->warn&W_FUEL?p->amb:p->acc,p->line,10);
  text(&F14,164,226,"Motor",p->dim,0);e=num(b,d->have_can?(uint32_t)clampf(d->temp_c+.5f,0,199):0,0,1);{const char*u="°C";while((*e++=*u++));}text(&F14,292,226,d->have_can?b:"-",p->fg,2);bar(164,250,128,d->have_can?clampf((d->temp_c-40)/85.f,0,1):0,d->warn&W_TEMP?p->red:p->acc,p->line,10);
  e=num(b,(uint32_t)(d->batt_v*10+.5f),1,3);{const char*u=" V";while((*e++=*u++));}text(&F14,312,226,"Akü",p->dim,0);text(&F20,312,243,b,d->warn&W_BAT?p->red:p->fg,0);
  e=num(b,d->hour,0,2);*e++=':';num(e,d->min,0,2);text(&F20,464,236,b,p->fg,2);}
