#include <cassert>
#include <cstring>
#include <cmath>
#include <cstdio>
#include <map>
#include "snapshot.h"
#include "CayenneLPP.h"
using std::isnan;
extern "C" {void begin_case(int,int);void step(int,int,int,int,int);int value(int);void wait_ms(int);}
struct TempBoard {int getBattMilliVolts(){return value(3);}float getMCUTemperature(){return 34.0f;}} _board;
struct Client {int permissions;};
bool gps_is_enabled(){return false;}
void gps_request_fresh_fix(){}
#include "adapt.h"
std::map<int,int> decode(int perms=1,int mask=0){
 uint8_t reply[200]={}; int n=reply_fake(reply,perms,mask);
 assert(n<=184 && n>=4);
 std::map<int,int> f;
 for(int i=4;i<n;){
  int ch=reply[i++],typ=reply[i++],len=typ==100?4:2;
  assert((typ==100||typ==116||typ==103)&&i+len<=n);
  int v=0;while(len--)v=256*v+reply[i++];
  if(typ==103)ch=101;
  assert(!f.count(ch));f[ch]=v;
 }
 return f;
}
t20_snapshot snap(){t20_snapshot v;assert(t20_read_snapshot(&v));return v;}
extern "C" {void interrupt_now(); void timeout_now();}
#include "radio.inc"
int main(){
 Radio r;
 begin_case(0,0);
 r.startReceive();assert(!r._in_recv_mode && r._t20_suspended);
 step(0,3800,1,0,0);assert(value(5)>0);
 r.recvRaw();assert(r._in_recv_mode && !r._t20_suspended && !r.sendRaw());
 step(5,3490,1,0,0);r.busy=true;r.recvRaw();assert(r._in_recv_mode);
 r.busy=false;r.recvRaw();assert(!r._in_recv_mode && r._t20_suspended);
 step(10,3590,1,0,0);r.recvRaw();assert(!r._in_recv_mode);
 step(15,3660,1,0,0);r.recvRaw();assert(r._in_recv_mode && !r.sendRaw());
 puts("PASS radio patch branches, cancellation, busy retry, hysteretic return and TX deny.");
 t20_snapshot p;
 begin_case(0,0);assert(!t20_read_snapshot(&p));
 step(1,3860,1,0,0);auto a=decode();
 assert(a.size()==13 && a.at(1)==386 && a.at(101)==340 && a.at(20)==386 && a.at(21)==400 && a.at(23)==400 && a.at(27)==1 && a.at(28)==1 && value(1)==0x85);
 assert(decode(0).size()==2&&decode(1,4).size()==2 && !t20_tx_allowed() && t20_rx_allowed());
 wait_ms(9999);assert(decode().size()==13);wait_ms(1);assert(decode().size()==2 && !t20_rx_allowed());
 puts("PASS inhibited boot, 11 board channels + base battery and die temperature, guest/mask filtering, stale at 10 s.");
 begin_case(1,0);for(int j=0;j<=12;j++)step(j*5,3750,1,0,0);
 assert(snap().enabled && value(0) && !t20_tx_allowed() && value(1)==(T20_CHARGE_MA==80?0x23:0x25) && value(2)==178);
 wait_ms(9000);timeout_now();assert(!value(0));
 step(71,3750,1,0,0);assert(snap().stale && !value(0) && !snap().fault);
 for(int j=0;j<=12;j++)step(76+5*j,3750,1,0,0);
 assert(snap().enabled && value(0));interrupt_now();assert(!t20_read_snapshot(&p));
 step(138,3750,1,0,0);assert(!snap().enabled && !value(0) && !snap().fault);
 step(140,3400,1,0,0);assert(!t20_rx_allowed());
 step(145,3600,1,0,0);assert(!t20_rx_allowed());
 step(150,3660,1,0,0);assert(t20_rx_allowed() && !t20_tx_allowed());
 puts("PASS simulated IRQ, software deadline, 11 s gap + recovery, RX hysteresis, TX veto.");
 for(int e=1;e<=5;e++){
  begin_case(1,0);step(1,3900,1,0,0);step(6,3900,e==3?0:1,0,e);auto f=snap();
  assert(f.fault&&!f.enabled&&!value(0));assert(f.off_verified==(e!=1&&e!=3));step(11,3900,1,0,0);assert(!value(0)&&snap().fault);
 }
 begin_case(1,1);step(1,3900,1,0,0);assert(!value(0)&&snap().fault&&!snap().off_verified);
 begin_case(1,2);assert(!t20_read_snapshot(&p));
 puts("PASS I2C failure, ADC failure, gate mismatch, reset, drift, wrong ID, absent bus.");
 for(int em: {0,1}){
  begin_case(em,0);
  for(int j=0;j<=120960;j++) {
   step(1+j*5,j==300?3500:3850,1,0,0);
   assert(snap().requested_mv==(j==120960?4200:4000));
   assert(!t20_tx_allowed());
  }
  assert(value(0)==em && value(2)==(em?198:70));
  a=decode();assert(a.at(20)==350 && a.at(21)==420 && a.at(22)==10080 && a.at(23)==420 && a.at(27)==1+em);
 }
 puts("PASS 2 x 120,961 board samples via ADC, command generation and C++ telemetry. 4.20 V only after a full week with a retained low.");
}
