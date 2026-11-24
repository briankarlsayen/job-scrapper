import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError, ProcessPoolExecutor

def run_with_timeout(func, timeout):
    # executor =  ThreadPoolExecutor()
    executor =  ProcessPoolExecutor(max_workers=1)
    future = executor.submit(func)
    try:
        result = future.result(timeout=timeout)
        print(result)
    except TimeoutError:
        # executor.terminate_workers()
        # future.cancel()
        executor.terminate_workers()
        raise TimeoutError(f"Function exceeded {timeout} seconds!")
    # executor.shutdown(wait=False, cancel_futures=True)
   

def run_long():
    time.sleep(60)
    print('Done sleeping')

try:
    run_with_timeout(run_long, 5)
except:
    print('Error in running main')
# with ThreadPoolExecutor() as executor:
#     future = executor.submit(main)
#     try:
#         result = future.result(timeout=10)
#         print(result)
#     except TimeoutError:
#         print("Main function timeout")
#         driver.quit()