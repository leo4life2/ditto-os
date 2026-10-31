#pragma once
#include <cstdint>
namespace BleRecovery {
constexpr uint32_t Magic=0xd1770b59;
struct Retained {uint32_t magic,armed,failures;};
inline int64_t delay(uint32_t failures) {
 return failures>=1 && failures<=3 ? (30000000LL<<(failures-1)):0;
}
inline int64_t failed(Retained& r) {
 r.armed=0;if(r.failures<4)r.failures++;
 return delay(r.failures);
}
inline int64_t boot(Retained& r,bool cold,bool unexpected=true) {
 if(cold || r.magic!=Magic){r={Magic,0,0};return 0;}
 if(r.armed && (unexpected || r.armed==2))return failed(r);
 r.armed=0;return 0;
}
inline void attempt(Retained& r){r.armed=1;}
inline void healthy(Retained& r){r.armed=0;r.failures=0;}
}
