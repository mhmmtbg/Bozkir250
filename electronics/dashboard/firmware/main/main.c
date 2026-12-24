/* Bozkir 250 gosterge: ESP32-S3-WROOM-1-N8R2 donanim katmani (ESP-IDF v5.3) */
#include <string.h>
#include <math.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "esp_sleep.h"
#include "esp_task_wdt.h"
#include "esp_ota_ops.h"
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_rgb.h"
#include "driver/gpio.h"
#include "driver/rtc_io.h"
#include "driver/ledc.h"
#include "driver/twai.h"
#include "driver/i2c_master.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "nvs_flash.h"
#include "nvs.h"
#include "dash.h"
static const char*TAG="dash";
/* sema ile ayni: electronics/dashboard/pcb/design.py */
enum{P_FUEL=1,P_IGN=2,P_VBAT=3,P_PCLK=47,P_DE=48,P_HS=38,P_VS=39,P_DISP=40,P_BL=41,P_CTX=42,P_CRX=37,P_SDA=35,P_SCL=36,P_WHEEL=44,P_STB=45};
static dash_t D;static SemaphoreHandle_t mx;static esp_lcd_panel_handle_t lcd;static i2c_master_dev_handle_t xio,als;static adc_oneshot_unit_handle_t adc;static adc_cali_handle_t cal;static nvs_handle_t nv;static SemaphoreHandle_t vs;
static volatile uint32_t w_cnt,w_per;static volatile int64_t w_last;
static uint32_t now(void){return(uint32_t)(esp_timer_get_time()/1000);}
static void IRAM_ATTR wheel_isr(void*a){(void)a;int64_t t=esp_timer_get_time();int64_t p=t-w_last;if(p<1500)return; /* >240 km/h: parazit */ w_last=t;w_per=p>4000000?0:(uint32_t)p;w_cnt++;}
static bool IRAM_ATTR on_vs(esp_lcd_panel_handle_t p,const esp_lcd_rgb_panel_event_data_t*e,void*u){(void)p;(void)e;(void)u;BaseType_t w=0;xSemaphoreGiveFromISR(vs,&w);return w;}
static esp_err_t wr(i2c_master_dev_handle_t d,uint8_t r,uint8_t v){uint8_t b[2]={r,v};return i2c_master_transmit(d,b,2,20);}
static esp_err_t rd(i2c_master_dev_handle_t d,uint8_t r,uint8_t*b,int n){return i2c_master_transmit_receive(d,&r,1,b,n,20);}
static void hw_init(void){
  gpio_config_t o={.pin_bit_mask=1ULL<<P_DISP|1ULL<<P_STB,.mode=GPIO_MODE_OUTPUT};ESP_ERROR_CHECK(gpio_config(&o));gpio_set_level(P_DISP,0);gpio_set_level(P_STB,0);
  gpio_config_t in={.pin_bit_mask=1ULL<<P_IGN,.mode=GPIO_MODE_INPUT};ESP_ERROR_CHECK(gpio_config(&in));
  ledc_timer_config_t lt={.speed_mode=LEDC_LOW_SPEED_MODE,.duty_resolution=LEDC_TIMER_10_BIT,.timer_num=0,.freq_hz=25000,.clk_cfg=LEDC_AUTO_CLK};ESP_ERROR_CHECK(ledc_timer_config(&lt));
  ledc_channel_config_t lc={.gpio_num=P_BL,.speed_mode=LEDC_LOW_SPEED_MODE,.channel=0,.timer_sel=0,.duty=0};ESP_ERROR_CHECK(ledc_channel_config(&lc));
  i2c_master_bus_config_t bc={.i2c_port=0,.sda_io_num=P_SDA,.scl_io_num=P_SCL,.clk_source=I2C_CLK_SRC_DEFAULT,.glitch_ignore_cnt=7};i2c_master_bus_handle_t bus;ESP_ERROR_CHECK(i2c_new_master_bus(&bc,&bus));
  i2c_device_config_t dc={.dev_addr_length=I2C_ADDR_BIT_LEN_7,.device_address=0x20,.scl_speed_hz=400000};ESP_ERROR_CHECK(i2c_master_bus_add_device(bus,&dc,&xio));dc.device_address=0x29;ESP_ERROR_CHECK(i2c_master_bus_add_device(bus,&dc,&als));
  if(wr(xio,3,0xFF)!=ESP_OK)ESP_LOGE(TAG,"TCA9534 yanit vermiyor");vTaskDelay(pdMS_TO_TICKS(100));if(wr(als,0x80,0x01)!=ESP_OK)ESP_LOGE(TAG,"LTR-303 yanit vermiyor");
  adc_oneshot_unit_init_cfg_t au={.unit_id=ADC_UNIT_1};ESP_ERROR_CHECK(adc_oneshot_new_unit(&au,&adc));adc_oneshot_chan_cfg_t ac={.atten=ADC_ATTEN_DB_12,.bitwidth=ADC_BITWIDTH_DEFAULT};ESP_ERROR_CHECK(adc_oneshot_config_channel(adc,ADC_CHANNEL_0,&ac));ESP_ERROR_CHECK(adc_oneshot_config_channel(adc,ADC_CHANNEL_2,&ac));
  adc_cali_curve_fitting_config_t cf={.unit_id=ADC_UNIT_1,.atten=ADC_ATTEN_DB_12,.bitwidth=ADC_BITWIDTH_DEFAULT};ESP_ERROR_CHECK(adc_cali_create_scheme_curve_fitting(&cf,&cal));
  gpio_config_t wc={.pin_bit_mask=1ULL<<P_WHEEL,.mode=GPIO_MODE_INPUT,.intr_type=GPIO_INTR_NEGEDGE};ESP_ERROR_CHECK(gpio_config(&wc));ESP_ERROR_CHECK(gpio_install_isr_service(ESP_INTR_FLAG_IRAM));ESP_ERROR_CHECK(gpio_isr_handler_add(P_WHEEL,wheel_isr,NULL));
  twai_general_config_t tg=TWAI_GENERAL_CONFIG_DEFAULT(P_CTX,P_CRX,TWAI_MODE_NORMAL);tg.rx_queue_len=32;twai_timing_config_t tt=TWAI_TIMING_CONFIG_500KBITS();twai_filter_config_t tf=TWAI_FILTER_CONFIG_ACCEPT_ALL();ESP_ERROR_CHECK(twai_driver_install(&tg,&tt,&tf));ESP_ERROR_CHECK(twai_start());ESP_ERROR_CHECK(twai_reconfigure_alerts(TWAI_ALERT_BUS_OFF|TWAI_ALERT_BUS_RECOVERED,NULL));
  esp_lcd_rgb_panel_config_t pc={.clk_src=LCD_CLK_SRC_DEFAULT,.data_width=16,.num_fbs=2,.bounce_buffer_size_px=LCD_W*8,.hsync_gpio_num=P_HS,.vsync_gpio_num=P_VS,.de_gpio_num=P_DE,.pclk_gpio_num=P_PCLK,.disp_gpio_num=-1,
    .data_gpio_nums={11,12,13,14,21, 16,17,18,8,9,10, 4,5,6,7,15}, /* B3..7 G2..7 R3..7 */
    .timings={.pclk_hz=9*1000*1000,.h_res=LCD_W,.v_res=LCD_H,.hsync_pulse_width=4,.hsync_back_porch=43,.hsync_front_porch=8,.vsync_pulse_width=4,.vsync_back_porch=12,.vsync_front_porch=8,.flags.pclk_active_neg=1},.flags.fb_in_psram=1};
  ESP_ERROR_CHECK(esp_lcd_new_rgb_panel(&pc,&lcd));esp_lcd_rgb_panel_event_callbacks_t cb={.on_vsync=on_vs};ESP_ERROR_CHECK(esp_lcd_rgb_panel_register_event_callbacks(lcd,&cb,NULL));ESP_ERROR_CHECK(esp_lcd_panel_reset(lcd));ESP_ERROR_CHECK(esp_lcd_panel_init(lcd));}
static void backlight(uint8_t v){ledc_set_duty(LEDC_LOW_SPEED_MODE,0,v*1023/255);ledc_update_duty(LEDC_LOW_SPEED_MODE,0);}
/* iki kopya yazilir: guc kesilirse biri saglam kalir */
static void save(void){static uint8_t s;dash_store_t t;xSemaphoreTake(mx,portMAX_DELAY);dash_seal(&D.st);t=D.st;D.dirty=false;xSemaphoreGive(mx);if(nvs_set_blob(nv,s?"b":"a",&t,sizeof t)==ESP_OK)nvs_commit(nv);s^=1;}
static void load(dash_store_t*o){dash_store_t a,b;size_t n=sizeof a;bool A=nvs_get_blob(nv,"a",&a,&n)==ESP_OK&&n==sizeof a&&dash_store_ok(&a);n=sizeof b;bool B=nvs_get_blob(nv,"b",&b,&n)==ESP_OK&&n==sizeof b&&dash_store_ok(&b);memset(o,0,sizeof*o);if(A&&(!B||a.odo_m>=b.odo_m))*o=a;else if(B)*o=b;}
static void can_task(void*u){(void)u;twai_message_t m;uint32_t tx=0;for(;;){if(twai_receive(&m,pdMS_TO_TICKS(20))==ESP_OK&&!m.rtr&&!m.extd){xSemaphoreTake(mx,portMAX_DELAY);dash_can(&D,m.identifier,m.data,m.data_length_code,now());xSemaphoreGive(mx);}
    uint32_t al=0;if(twai_read_alerts(&al,0)==ESP_OK){if(al&TWAI_ALERT_BUS_OFF)twai_initiate_recovery();if(al&TWAI_ALERT_BUS_RECOVERED)twai_start();}
    if(now()-tx>=100){tx=now();twai_message_t t={.identifier=0x200};xSemaphoreTake(mx,portMAX_DELAY);t.data_length_code=dash_tx(&D,t.data);xSemaphoreGive(mx);twai_transmit(&t,0);}}}
static void io_task(void*u){(void)u;TickType_t k=xTaskGetTickCount();float ohm=30,vb=12.6f;uint16_t lux=2000;uint32_t n=0;esp_task_wdt_add(NULL);
  for(;;){vTaskDelayUntil(&k,pdMS_TO_TICKS(5));esp_task_wdt_reset();uint8_t x=0;bool ok=rd(xio,0,&x,1)==ESP_OK;
    if(n%4==0){int a=0,mv=0;if(adc_oneshot_read(adc,ADC_CHANNEL_0,&a)==ESP_OK&&adc_cali_raw_to_voltage(cal,a,&mv)==ESP_OK){float v=mv/1000.f;ohm=v<4.5f?220.f*v/(5.f-v):999;}if(adc_oneshot_read(adc,ADC_CHANNEL_2,&a)==ESP_OK&&adc_cali_raw_to_voltage(cal,a,&mv)==ESP_OK)vb=mv*.011f+.35f; /* 100k/10k + D1 */}
    if(n%20==0){uint8_t b[4];if(rd(als,0x88,b,4)==ESP_OK){uint32_t l=(b[3]<<8|b[2]);lux=l>65535?65535:l;}}
    xSemaphoreTake(mx,portMAX_DELAY);if(ok)dash_inputs(&D,x^0xF8); /* 0..2 +12V aktif, 3..7 saseye aktif */
    dash_wheel(&D,w_cnt,w_per,now());dash_analog(&D,ohm,vb,lux);dash_tick(&D,now());uint8_t bl=dash_backlight(&D);bool dirty=D.dirty;uint32_t odo=D.st.odo_m;xSemaphoreGive(mx);
    static uint32_t so,st;if(n%20==0)backlight(bl);if(dirty&&(odo-so>=1000||(now()-st>60000))){so=odo;st=now();save();}
    static int off;if(gpio_get_level(P_IGN))off=0;else if(++off>40){ /* 200 ms kontak kapali */
      save();backlight(0);gpio_set_level(P_DISP,0);twai_stop();gpio_set_level(P_STB,1);gpio_hold_en(P_STB);wr(als,0x80,0);esp_sleep_enable_ext0_wakeup(P_IGN,1);esp_deep_sleep_start();}
    n++;}}
void app_main(void){gpio_hold_dis(P_STB);mx=xSemaphoreCreateMutex();vs=xSemaphoreCreateBinary();
  if(nvs_flash_init()!=ESP_OK){ESP_ERROR_CHECK(nvs_flash_erase());ESP_ERROR_CHECK(nvs_flash_init());}ESP_ERROR_CHECK(nvs_open("dash",NVS_READWRITE,&nv));dash_store_t s;load(&s);hw_init();dash_init(&D,&s,now());
  void*fb[2];ESP_ERROR_CHECK(esp_lcd_rgb_panel_get_frame_buffer(lcd,2,&fb[0],&fb[1]));dash_draw(&D,fb[0]);dash_draw(&D,fb[1]);gpio_set_level(P_DISP,1);
  xTaskCreatePinnedToCore(can_task,"can",4096,NULL,12,NULL,0);xTaskCreatePinnedToCore(io_task,"io",4096,NULL,15,NULL,0);esp_ota_mark_app_valid_cancel_rollback();
  static dash_t v;int i=0;esp_task_wdt_add(NULL);for(;;){esp_task_wdt_reset();xSemaphoreTake(mx,portMAX_DELAY);v=D;xSemaphoreGive(mx);i^=1;dash_draw(&v,fb[i]);esp_lcd_panel_draw_bitmap(lcd,0,0,LCD_W,LCD_H,fb[i]);xSemaphoreTake(vs,0);xSemaphoreTake(vs,pdMS_TO_TICKS(100));vTaskDelay(pdMS_TO_TICKS(12));}}
