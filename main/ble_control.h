#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <cstdio>
namespace BleControl {
constexpr size_t Size=44;
// A separate clock message never changes the microphone/dictation lease.
constexpr size_t ClockSize=16;
struct Clock {uint16_t sequence=0;int64_t epoch_ms=0;int32_t utc_offset=0;};
inline bool decodeClock(const uint8_t* p,size_t n,Clock& c) {
 if(n!=ClockSize || p[0]!=3 || p[1]!=0)return false;
 uint64_t epoch=0;uint32_t offset=0;
 for(int i=0;i<8;i++)epoch|=uint64_t(p[4+i])<<(8*i);
 for(int i=0;i<4;i++)offset|=uint32_t(p[12+i])<<(8*i);
 c.sequence=uint16_t(p[2])|(uint16_t(p[3])<<8);
 c.epoch_ms=int64_t(epoch);c.utc_offset=int32_t(offset);
 return c.sequence && epoch>=1577836800000ULL && epoch<=4102444800000ULL &&
        c.utc_offset>=-50400 && c.utc_offset<=50400;
}
inline void timezone(int32_t offset,char (&out)[32]) {
 // POSIX TZ uses the opposite sign from seconds east of UTC.
 int v=offset<0?-offset:offset;
 snprintf(out,sizeof(out),"UTC%c%d:%02d:%02d",offset<0?'+':'-',v/3600,(v/60)%60,v%60);
}
struct Command {bool dictating=false,audio=false;uint32_t sequence=0;char client[37]={};const char* kind=nullptr;};
inline bool decode(const uint8_t* p,size_t n,Command& c) {
 if(n!=Size||(p[0]!=1&&p[0]!=2)||p[1]>(p[0]==1?1:3)||p[2]>3||p[3]!=0)return false;
 c.dictating=p[1]&1;c.audio=p[0]==2&&(p[1]&2);c.sequence=uint32_t(p[4])|(uint32_t(p[5])<<8)|(uint32_t(p[6])<<16)|(uint32_t(p[7])<<24);
 if((p[2]==0)!=(c.sequence==0))return false;
 for(unsigned i=0;i<36;i++){
  const bool dash=i==8||i==13||i==18||i==23;
  if(dash?p[8+i]!='-':!((p[8+i]>='0'&&p[8+i]<='9')||(p[8+i]>='A'&&p[8+i]<='F')||(p[8+i]>='a'&&p[8+i]<='f')))return false;
 }
 memcpy(c.client,p+8,36);c.client[36]=0;
 c.kind=p[2]==1?"end":p[2]==2?"enter":p[2]==3?"undo":nullptr;
 return true;
}
}
