from concurrent.futures import ThreadPoolExecutor 


def worker(n) :
    print(f"Worker {n} started")

with ThreadPoolExecutor(max_workers=3) as executor : 
    for i in range(100) : 
        executor.submit(worker , n=i)