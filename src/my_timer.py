import time

START = time.perf_counter()

def elapsed():
    return time.perf_counter() - START

