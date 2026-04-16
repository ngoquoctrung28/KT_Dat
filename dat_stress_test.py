import os
import psutil
import time
import gc
from dat_engine_pro import DatEnginePro

def get_mem_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024) # MB

def run_stress_test():
    try:
        if os.name == 'nt':
            os.system('chcp 65001 > nul')
    except: pass

    print("="*50)
    print("DAT ENGINE PRO: STRESS TEST SUITE")
    print("="*50)
    
    engine = DatEnginePro()
    start_mem = get_mem_usage()
    print(f"Initial Memory: {start_mem:.2f} MB")
    
    # 1. Memory Leak Test: 20 sequential lookups
    print("\n[1] Testing Memory Stability (20 iterations)...")
    for i in range(20):
        # Using a common name to trigger multiple S2 results
        # We also pass a fake CCCD to trigger failover to S2
        engine.get_student_data(input_name="An", input_cccd="FAKE_CCCD")
        if (i+1) % 5 == 0:
            current_mem = get_mem_usage()
            print(f"  Iter {i+1:2d}: {current_mem:.2f} MB (Delta: {current_mem - start_mem:+.2f} MB)")
    
    gc.collect()
    final_mem = get_mem_usage()
    print(f"Final Memory (after GC): {final_mem:.2f} MB")
    print(f"Total Leakage: {final_mem - start_mem:.2f} MB")
    
    # 2. Name Search Load Test
    print("\n[2] Testing Multi-Result Name Search...")
    start_time = time.time()
    results = engine.get_student_data(input_name="Bình", input_cccd=None)
    duration = time.time() - start_time
    print(f"  Found {len(results)} students named 'Bình'")
    print(f"  Execution Time: {duration:.2f} seconds")
    
    # 3. Failover Timing Test
    print("\n[3] Testing Failover Timing (S1 Fail -> S2 Action)...")
    # Provide a CCCD that doesn't exist on S1 to force wait and jump to S2
    start_time = time.time()
    results = engine.get_student_data(input_name="TRANG", input_cccd="99999999999")
    duration = time.time() - start_time
    print(f"  Failover Result: {'Success' if results else 'Empty'}")
    print(f"  Failover Latency: {duration:.2f} seconds (S1 timeout + S2 fetch)")
    
    print("\n" + "="*50)
    print("TEST SUITE COMPLETE")
    print("="*50)

if __name__ == "__main__":
    run_stress_test()
