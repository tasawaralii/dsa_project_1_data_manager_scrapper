from utils.timer import timeit

@timeit
def bubbleSort(data,key,start=0,end=None, reverse=False):
    if end is None:
        end = len(data)
        
    arr = data
        
    for i in range(start,end-1):
        is_swap = False
        for j in range(start,end-1-i):
            if (arr[j][key] > arr[j+1][key] and not reverse) or (arr[j][key] < arr[j+1][key] and reverse):
                arr[j], arr[j+1] = arr[j+1], arr[j]
                is_swap = True
        if not is_swap:
            break
    return arr

if __name__ == "__main__":
    data = [
        {"id":9,"name":"attack"},
        {"id":7,"name":"black"},
        {"id":1,"name":"classroom"},
        {"id":3,"name":"death"},
        
    ]
    
    sorted, _ = bubbleSort(data,key="name")
    for d in sorted:
        print(d)
