"""Inject advertising failures into the production recovery path."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from storage_hygiene import scratch_directory
source=(ROOT/'main/ble_remote.cpp').read_text()
body=source[source.index('static void advertise(){'):source.index('static void retry_advertising(')]
prefix=r'''
#include <atomic>
#include <cassert>
#include <cstdint>
#include <cstdio>
constexpr int BLE_HS_CONN_HANDLE_NONE=65535;
constexpr int BLE_HS_ENOMEM=6;
constexpr int BLE_HS_ADV_F_DISC_GEN=1,BLE_HS_ADV_F_BREDR_UNSUP=2;
constexpr int BLE_GAP_CONN_MODE_UND=1,BLE_GAP_DISC_MODE_GEN=1,BLE_HS_FOREVER=0;
struct ble_uuid128_t{};const ble_uuid128_t service{};
struct ble_hs_adv_fields{int flags=0,num_uuids128=0,uuids128_is_complete=0,name_len=0,name_is_complete=0;ble_uuid128_t* uuids128=nullptr;uint8_t* name=nullptr;};
struct ble_gap_adv_params{int conn_mode=0,disc_mode=0,itvl_min=0,itvl_max=0;};
std::atomic<int> connection{BLE_HS_CONN_HANDLE_NONE};
std::atomic<unsigned> advertising_attempts{0},advertising_errors{0};
std::atomic<uint32_t> injected_advertising_failures{0};
std::atomic<int> advertising_result{0};
int address_type=0,gap=0,fail_stage=0,start_calls=0;
bool synced=true,active=false;
bool ble_hs_synced(){return synced;}bool ble_gap_adv_active(){return active;}
int ble_gap_adv_set_fields(ble_hs_adv_fields*){return fail_stage==1?21:0;}
int ble_gap_adv_rsp_set_fields(ble_hs_adv_fields*){return fail_stage==2?22:0;}
template<class... Args> int ble_gap_adv_start(Args...){start_calls++;if(fail_stage==3)return 23;active=true;return 0;}
'''
suffix=r'''
int main(){
 for(int stage=1;stage<=3;stage++){
  active=false;fail_stage=stage;unsigned attempts=advertising_attempts,errors=advertising_errors;
  advertise();assert(!active&&advertising_attempts==attempts+1&&advertising_errors==errors+1&&advertising_result==20+stage);
  fail_stage=0;advertise();assert(active&&advertising_result==0);
  unsigned stable=advertising_attempts;for(int i=0;i<100;i++)advertise();assert(advertising_attempts==stable);
 }
 active=false;connection=5;unsigned n=advertising_attempts;advertise();assert(advertising_attempts==n);
 connection=BLE_HS_CONN_HANDLE_NONE;synced=false;advertise();assert(advertising_attempts==n);
 synced=true;advertise();assert(active&&advertising_attempts==n+1);
 for(int i=0;i<1000;i++){active=false;fail_stage=3;advertise();assert(!active);fail_stage=0;advertise();assert(active);}
 puts("PASS: production advertising retries recover from every setup/start failure; active connections, active advertising and unsynced host stay untouched; 1000 failure/recovery cycles");
}
'''
with scratch_directory('ble-advertising',reserve_mib=16) as p:
 (p/'test.cpp').write_text(prefix+body+suffix)
 subprocess.run(['clang++','-std=c++17','-fsanitize=address,undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
