/* Bozkir 250 gosterge cekirdegi. Donanimdan bagimsiz C11: ESP32-S3, PC ve WASM'de ayni kod calisir. */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#define LCD_W 480
#define LCD_H 272
enum{IN_LEFT=1,IN_RIGHT=2,IN_HIGH=4,IN_NEUTRAL=8,IN_OIL=16,IN_STAND=32,IN_BTNA=64,IN_BTNB=128};
enum{W_OIL=1,W_TEMP=2,W_BAT=4,W_FUEL=8,W_MIL=16,W_CAN=32,W_STAND=64};
typedef struct{ /* kalici (NVS) */
  uint32_t magic,odo_m,trip_a_m,trip_b_m,run_s;uint8_t page,bright,theme,mph;uint32_t crc;}dash_store_t;
typedef struct{
  uint32_t now;                                   /* ms */
  float rpm,speed,temp_c,batt_v,fuel;             /* filtrelenmis */
  uint8_t gear,throttle,flags,inputs,warn;uint16_t lux;int8_t ambient;
  uint32_t t_can,t_pulse,t_oil,t_acc;float dist_frac;uint32_t pulses,pulse_us;
  bool night,have_can,moving,dirty;uint8_t hour,min;uint32_t clk_ms;
  uint32_t a_down,b_down;bool a_long,b_long;uint8_t db_raw,db_cnt[8];uint32_t boot;
  dash_store_t st;}dash_t;
void dash_init(dash_t*,const dash_store_t*,uint32_t now);
void dash_can(dash_t*,uint32_t id,const uint8_t*d,uint8_t len,uint32_t now);
void dash_inputs(dash_t*,uint8_t raw);            /* 5 ms'de bir, 1 = aktif */
void dash_wheel(dash_t*,uint32_t pulses,uint32_t period_us,uint32_t now);
void dash_analog(dash_t*,float fuel_ohm,float batt_v,uint16_t lux);
void dash_tick(dash_t*,uint32_t now);
void dash_draw(const dash_t*,uint16_t*fb);
uint8_t dash_backlight(const dash_t*);            /* 0..255 */
uint8_t dash_tx(const dash_t*,uint8_t d[8]);      /* 0x200 */
void dash_seal(dash_store_t*);
bool dash_store_ok(const dash_store_t*);
