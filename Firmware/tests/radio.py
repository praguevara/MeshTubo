"""Compile the actual RX/TX decisions extracted from the applied patch text."""
from pathlib import Path
import sys
patch = Path('tx-guard.patch').read_text()
def snippet(func):
    hunk=patch.split('LoRaRadio::'+func+'(',1)[1].split('+#if ',1)[1].split('+#endif',1)[0].splitlines()
    return '\n'.join(line[1:] for line in hunk[1:])
Path(sys.argv[1]).write_text('''
struct Radio {
 int _in_recv_mode=0,_t20_suspended=0,_dev=0;
 bool _config_cached=false,busy=false;
 int atomic_get(int *v) {return *v;}
 void atomic_set(int *v,int n){*v=n;}
 bool atomic_cas(int *v,int old,int n){ if(*v!=old)return false;*v=n;return true;}
 int lora_recv_async(int,void*,void*) {return busy?-1:0;}
 bool isTxActive(){return false;}
 void startReceive(){
 '''+snippet('startReceive')+'''
  _in_recv_mode=1;
 }
 int recvRaw(){
 '''+snippet('recvRaw')+'''
  return 0;
 }
 bool sendRaw(){
 '''+snippet('sendRaw')+'''
  return true;
 }
};
''')
