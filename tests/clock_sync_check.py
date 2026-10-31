"""Exercise the production Swift clock scheduler and decode its bytes in C++."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from storage_hygiene import scratch_directory

swift=r'''
import Foundation
let epoch=1793066400.125
func packet(_ ack:UInt16=0,_ valid:Bool=true)->[String:Any] {
 return ["clock_capable":true,"clock_valid":valid,"clock_sequence":ack]
}
func next(_ c:inout RemoteClock,_ uptime:Double=100,_ delta:Double=0,_ offset:Int = -25200,_ busy:Bool=false)->Data? {
 return c.frame(now:Date(timeIntervalSince1970:epoch+delta),uptime:uptime,offset:offset,busy:busy)
}
var c=RemoteClock()
precondition(next(&c)==nil) // Old firmware: never send unsupported commands.
c.observe(packet(41,false))
precondition(next(&c,100,0,-25200,true)==nil) // Audio and actions take priority.
let bytes=next(&c)!
precondition(c.pending==42 && bytes.count==16)
try bytes.write(to:URL(fileURLWithPath:CommandLine.arguments[1]))
precondition(next(&c,102,2)==nil)
precondition(next(&c,103,3) != nil && c.pending==43) // Bounded retry until applied ACK.
c.observe(packet(42));precondition(c.pending==43) // Stale ACK does not count.
c.observe(packet(43));precondition(c.pending==0 && c.confirmed==1)
precondition(next(&c,104,4)==nil && next(&c,162,62)==nil)
precondition(next(&c,163,63) != nil) // Minute maintenance.
c.observe(packet(c.pending))
precondition(next(&c,167,67,-28800) != nil) // DST / travel changes.
c.observe(packet(c.pending))
precondition(next(&c,171,-3600,-28800) != nil) // Mac clock moved backwards.
c.observe(packet(c.pending))
precondition(next(&c,175,3600,-28800) != nil) // Or forwards.
c=RemoteClock();c.observe(packet(UInt16.max))
precondition(next(&c) != nil && c.pending==1) // Reconnect and sequence wrap.
c=RemoteClock();c.observe(packet());precondition(next(&c,100,0,50401)==nil)
precondition(c.frame(now:Date(timeIntervalSince1970:0),uptime:100,offset:0,busy:false)==nil)
// Legacy frame remains readable; reserved feature bits default to false.
var legacy=Data(repeating:0,count:28);legacy[15]=1
let p=decodeRemotePacket(legacy,after:0)!
precondition(p["clock_capable"] as? Bool == false)
print("PASS: capability gating, action/audio priority, applied ACK/retry, minute sync, DST, clock jumps, reconnect, wrap, old packet compatibility")
'''
cpp=r'''
#include "ble_control.h"
#include <cassert>
#include <fstream>
#include <iterator>
#include <vector>
#include <cstdlib>
#include <ctime>
int main(int argc,char** argv) {
 assert(argc==2);std::ifstream file(argv[1],std::ios::binary);
 std::vector<uint8_t> b((std::istreambuf_iterator<char>(file)),{});
 BleControl::Clock c;
 assert(BleControl::decodeClock(b.data(),b.size(),c));
 assert(c.sequence==42 && c.epoch_ms==1793066400125LL && c.utc_offset==-25200);
 BleControl::Command command;assert(!BleControl::decode(b.data(),b.size(),command));
 for(size_t n=0;n<16;n++)assert(!BleControl::decodeClock(b.data(),n,c));
 auto good=b;
 b.push_back(0);assert(!BleControl::decodeClock(b.data(),b.size(),c));b=good;
 for(int i=0;i<2;i++){b[i]=255;assert(!BleControl::decodeClock(b.data(),16,c));b=good;}
 b[2]=b[3]=0;assert(!BleControl::decodeClock(b.data(),16,c));b=good;
 for(uint64_t epoch:{0ULL,1577836799999ULL,1577836800000ULL,4102444800000ULL,4102444800001ULL,~0ULL}) {
  for(int i=0;i<8;i++)b[4+i]=epoch>>(i*8);
  assert(BleControl::decodeClock(b.data(),16,c)==(epoch>=1577836800000ULL&&epoch<=4102444800000ULL));
 }b=good;
 for(int32_t offset:{-50401,-50400,-25200,0,20700,50400,50401,INT32_MIN,INT32_MAX}) {
  for(int i=0;i<4;i++)b[12+i]=uint32_t(offset)>>(i*8);
  bool valid=offset>=-50400&&offset<=50400;
  assert(BleControl::decodeClock(b.data(),16,c)==valid);
  if(valid){char tz[32];BleControl::timezone(offset,tz);setenv("TZ",tz,1);tzset();
   time_t when=1793066400;tm local={};localtime_r(&when,&local);assert(local.tm_gmtoff==offset);
  }
 }
 puts("PASS: actual Swift frame -> firmware decoder; bounds, truncation, reserved fields, POSIX offset signs and fractional-hour zones");
}
'''
service=(ROOT/'main/services.cpp').read_text()
clock_body=service[service.index('bool sync_clock('):service.index('static void flush_settings()')]
clock_test=r'''
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <ctime>
#include <cassert>
#include <sys/time.h>
constexpr int clock_mutex=1,state_mutex=2,portMAX_DELAY=0;
void xSemaphoreTake(int,int){}void xSemaphoreGive(int){}
char pending_timezone[96]{};
struct {bool sleeping=true,bridge=false;int brightness=10,revision=0,last_activity_us=123;}state;
int saves=0,writes=0;int64_t rtc=0;timeval applied={};bool fail=false;
void save(){saves++;}
void board_clock_write(int64_t epoch){writes++;rtc=epoch;}
int fake_settimeofday(const timeval* tv,const void*){if(fail)return -1;applied=*tv;return 0;}
#define settimeofday fake_settimeofday
'''+clock_body+r'''
int main(){
 setenv("TZ","UTC0",1);
 assert(sync_clock(1793066400125,"UTC+7:00:00"));
 assert(applied.tv_sec==1793066400 && applied.tv_usec==125000 && rtc==1793066400);
 assert(saves==1 && writes==1 && !strcmp(pending_timezone,"UTC+7:00:00"));
 assert(sync_clock(1793066460125,"UTC+7:00:00") && saves==1 && writes==2);
 assert(sync_clock(1793066520125,"UTC-5:45:00") && saves==2);
 assert(state.sleeping && state.last_activity_us==123 && state.brightness==10 && state.revision==3);
 assert(sync_clock(1793066580125,nullptr) && saves==2 && !strcmp(getenv("TZ"),"UTC-5:45:00"));
 int revisions=state.revision;fail=true;
 assert(!sync_clock(1793066580125,"UTC0") && state.revision==revisions && saves==2);
 assert(!sync_clock(0,"UTC0") && !sync_clock(4102444800001LL,"UTC0"));
 char big[97];memset(big,'a',96);big[96]=0;assert(!sync_clock(1793066400125,big));
 puts("PASS: production clock application preserves sleep/activity/brightness; millisecond precision; RTC update; no repeated timezone flash writes; failure and bounds handling");
}
'''
with scratch_directory('clock-sync',reserve_mib=40) as p:
 (p/'main.swift').write_text(swift);(p/'clock.cpp').write_text(cpp)
 subprocess.run(['swiftc','-O','-framework','Cocoa','-framework','CoreBluetooth',str(ROOT/'host/mac-remote/Bluetooth.swift'),str(p/'main.swift'),'-o',str(p/'clock-swift')],check=True)
 subprocess.run([str(p/'clock-swift'),str(p/'clock.bin')],check=True)
 subprocess.run(['clang++','-std=c++17','-fsanitize=address,undefined','-I'+str(ROOT/'main'),str(p/'clock.cpp'),'-o',str(p/'clock-cpp')],check=True)
 subprocess.run([str(p/'clock-cpp'),str(p/'clock.bin')],check=True)
 (p/'clock-apply.cpp').write_text(clock_test)
 subprocess.run(['clang++','-std=c++17','-fsanitize=address,undefined',str(p/'clock-apply.cpp'),'-o',str(p/'clock-apply')],check=True)
 subprocess.run([str(p/'clock-apply')],check=True)
