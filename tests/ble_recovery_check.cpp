#include "ble_recovery.h"
#include <cassert>
#include <cstdio>
int main(){
 using namespace BleRecovery;
 Retained r{0x1234,99,99};assert(boot(r,false)==0&&r.magic==Magic&&!r.armed&&!r.failures);
 attempt(r);assert(boot(r,false)==30000000&&r.failures==1&&!r.armed);
 attempt(r);assert(boot(r,false)==60000000&&r.failures==2);
 attempt(r);assert(boot(r,false)==120000000&&r.failures==3);
 attempt(r);assert(boot(r,false)==0&&r.failures==4); // bounded, never a tight crash loop
 assert(boot(r,true)==0&&!r.failures&&!r.armed); // real power-on restores the retry budget
 attempt(r);healthy(r);assert(boot(r,false)==0&&!r.failures); // unrelated later panic is not a startup fault
 assert(failed(r)==30000000);attempt(r);healthy(r);assert(!r.failures&&!r.armed);
 for(int i=0;i<100;i++){attempt(r);assert(boot(r,false,false)==0&&!r.failures&&!r.armed);}
 r.armed=2;assert(boot(r,false,false)==30000000);healthy(r);
 for(int i=0;i<10000;i++){attempt(r);assert(boot(r,false)==30000000);healthy(r);assert(boot(r,false)==0);}
 puts("PASS: delayed 30/60/120-second startup recovery, bounded repeated failure, cold-power recovery, healthy reset and 10000 repeated cycles");
}
