#include <stdbool.h>
#include <stdlib.h>
#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <string.h>
#define DT_NODE_HAS_PROP(a,b) emulator
#define DEVICE_DT_GET(a) (&device22)
#define ADC_DT_SPEC_GET(a) {0}
#define GPIO_DT_SPEC_GET(a,b) {0}
#define DT_PROP(a,b) MULT
#define GPIO_ACTIVE_HIGH 0
#define DT_GPIO_FLAGS(a,b) GPIO_ACTIVE_HIGH
#define BUILD_ASSERT(e,m) _Static_assert(e,m)
#define GPIO_INPUT 1
#define GPIO_OUTPUT_INACTIVE 2
#define K_THREAD_STACK_DEFINE(a,b) static int a
#define ARG_UNUSED(x) (void)x
#define SYS_INIT(...)
#define printk(...) ((void)0)
#define k_thread_create(...) (void)0
struct device{int id;}device22={22};
struct gpio_dt_spec{int n;};
struct adc_dt_spec{int n;};
struct adc_sequence{void *buffer;size_t buffer_size;};
struct k_spinlock{int n;};
struct k_thread{int n;};
typedef int k_spinlock_key_t;
static uint8_t regfile[13];
static bool emulator,sim_ce,disconnected,adc_err,stuck,no_bus,ever;
static int64_t sim_now;
static int rawadc,reads;
#define gpio_is_ready_dt(x) true
#define gpio_pin_configure_dt(x,y) (sim_ce=false,0)
#define device_is_ready(b) (!no_bus)
#define adc_is_ready_dt(x) true
#define adc_channel_setup_dt(x) 0
#define adc_sequence_init_dt(x,y) 0
#define k_uptime_get() (sim_now)
#define k_spin_lock(x) 0
#define k_spin_unlock(x,y) (void)y
#define k_busy_wait(x) (void)0
#define k_msleep(x) (sim_now+=(x))
#define gpio_pin_set_dt(x,p) (sim_ce=(p),ever|=sim_ce,0)
#define gpio_pin_get_dt(x) ((x)==&alert?0:(stuck?1:sim_ce))
static int i2c_reg_read_byte(const struct device*b,int a,int r,uint8_t*v){
 assert(b->id==22 && a==0x6a && r<13);
 if(disconnected)return -EIO;
 *v=regfile[r];return 0;
}
static int i2c_reg_write_byte(const struct device*b,int a,int r,uint8_t v){
 assert(b->id==22 && a==0x6a && r>=3 && r<12);
 if(disconnected)return -EIO;
 regfile[r]=v;return 0;
}
static int adc_read_dt(const struct adc_dt_spec*s,struct adc_sequence*q){
 assert(q->buffer_size==2);reads++;
 if(adc_err)return -EIO;
 *(int16_t*)q->buffer=rawadc;return 0;
}
struct gpio_callback{int n;};
struct k_timer{int n;};
#define K_SEM_DEFINE(a,b,c) int a
#define K_TIMER_DEFINE(a,b,c) struct k_timer a
#define k_timer_start(...) ((void)0)
#define k_sem_give(...) ((void)0)
#define k_sem_take(...) 0
#define gpio_init_callback(...) ((void)0)
#define gpio_add_callback(...) 0
#define gpio_pin_interrupt_configure_dt(...) 0
static int radio_events;
void t20_wake_radio(void){radio_events++;}
bool t20_guard_linked(void){return true;}
#include "board_init.c"
void interrupt_now(void){interrupt(0,0,1);}
void timeout_now(void){expire(0);}
void begin_case(int em,int err){
 memset(regfile,0,sizeof(regfile));regfile[12]=err==1?0:0x41;regfile[3]=70;regfile[4]=5;
 memset(&policy,0,sizeof(policy));memset(&latest,0,sizeof(latest));memset(&bq,0,sizeof(bq));
 lease=-1;pending=expired=gpio_error=alert_ok=false;sim_now=0;stamp=-1;no_bus=err==2;disconnected=stuck=ever=sim_ce=adc_err=false;emulator=em;
 int res=t20_init();if(no_bus){assert(res==-ENODEV);return;}
 assert(res==0);bq_boot(&io,&bq);assert(!sim_ce);
}
void step(int sec,int mv,int stat0,int stat1,int err){
 sim_now=(int64_t)sec*1000;rawadc=(mv*4096+5400)/10800;
 regfile[0]=stat0;regfile[1]=stat1;
 disconnected=err==1;adc_err=err==2;stuck=err==3;
 if(err==4){regfile[4]=5;regfile[3]=70;}
 if(err==5)regfile[7]^=1;
 reads=0;sample();assert(adc_err || reads==8 || reads==168);
 assert(emulator || !ever);
}
int value(int k){
 switch(k){
 case 0:return sim_ce;
 case 1:return regfile[4];
 case 2:return regfile[3];
 case 3:return rawadc*MULT/4096;
 case 4:return sim_now/1000;
 case 5:return radio_events;
 }
 return -1;
}
void wait_ms(int x){sim_now+=x;}
