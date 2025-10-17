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

def compare(a,b,reverse):
    return (a > b and not reverse) or (a < b and reverse)
    
@timeit
def selectionSort(data,key,start=0,end=None,reverse=False):
    if end is None:
        end = len(data)
    
    arr = data
    
    for i in range(start, end-1):
        wrong = i
        for j in range(i+1,end):
            if compare(arr[wrong][key],arr[j][key],reverse):
                wrong = j
        arr[i],arr[wrong] = arr[wrong], arr[i]
    
    return arr

@timeit
def insertionSort(data,key,start=0,end=None,reverse=False):
    if end is None:
        end = len(data)

    arr = data
    
    for i in range(start+1,end):
        temp = arr[i]
        j = i
        while j > start and compare(arr[j-1][key],temp[key],reverse):
            arr[j] = arr[j-1]
            j -= 1
        arr[j] = temp
    
    return arr    

@timeit
def mergeSort(data,key,start=0,end=None,reverse=False):
            
    def merge(arr,key,left,mid,right):
        n1 = mid - left + 1
        n2 = right - mid
        
        l = arr[left:mid+1]
        r = arr[mid+1:right+1]
        
        i,j = 0,0
        k = left
        
        while i < n1 and j < n2:
            if compare(r[j][key],l[i][key],reverse):
                arr[k] = l[i]
                i += 1
            else:
                arr[k] = r[j]
                j += 1
            k += 1
        while i < n1:
            arr[k] = l[i]
            i += 1
            k += 1
        while j < n2:
            arr[k] = r[j]
            j += 1
            k += 1
            
    def sort(arr,key,start,end,reverse):
        
        if end <= start:
            return []
        
        mid = (start + end) // 2
        
        sort(arr,key,start,mid,reverse)
        sort(arr,key,mid+1,end,reverse)
        
        merge(arr,key,start,mid,end)
    
    if end is None:
        end = len(data) - 1
        
    arr = data

    sort(arr,key,start,end,reverse)    
    
    return arr

@timeit
def quickSort(data, key, start=0, end=None, reverse=False):
    def partition(arr, key, low, high, reverse):
        pivot = arr[low]
        i = low - 1
        j = high + 1

        while True:
            # Move i to the right
            while True:
                i += 1
                if not compare(pivot[key],arr[i][key],reverse):
                    break

            # Move j to the left
            while True:
                j -= 1
                if not compare(arr[j][key],pivot[key], reverse):
                    break

            if i >= j:
                return j

            arr[i], arr[j] = arr[j], arr[i]

    def sort(arr, key, low, high, reverse):
        if low < high:
            p = partition(arr, key, low, high, reverse)
            sort(arr, key, low, p, reverse)
            sort(arr, key, p + 1, high, reverse)

    if end is None:
        end = len(data) - 1

    sort(data, key, start, end, reverse)
    return data

@timeit
def countSort(data, key, start=0, end=None, reverse=False):
    if end is None:
        end = len(data) - 1
    arr = data[start:end+1]

    # Extract the key values
    keys = [item[key] for item in arr]

    min_key = min(keys)
    max_key = max(keys)

    range_key = max_key - min_key + 1

    count = [0] * range_key
    output = [None] * len(arr)

    # Count occurrences
    for k in keys:
        count[k - min_key] += 1

    if not reverse:
        # Accumulate counts
        for i in range(1, range_key):
            count[i] += count[i - 1]
    else:
        # For reverse, accumulate from the end
        for i in range(range_key - 2, -1, -1):
            count[i] += count[i + 1]

    # Build output array
    for i in reversed(range(len(arr))):
        k = keys[i] - min_key
        count[k] -= 1
        output[count[k]] = arr[i]

    # Copy back to original array
    data[start:end+1] = output

    return data

@timeit
def radixSort(data, key, start=0, end=None, reverse=False):
    if end is None:
        end = len(data) - 1
    arr = data[start:end+1]

    def counting_sort_on_digit(arr, digit_place, reverse):
        n = len(arr)
        output = [None] * n
        count = [0] * 10

        # Count occurrences of each digit
        for item in arr:
            digit = (item[key] // digit_place) % 10
            count[digit] += 1

        if not reverse:
            for i in range(1, 10):
                count[i] += count[i - 1]
        else:
            for i in range(8, -1, -1):
                count[i] += count[i + 1]

        # Build output array
        for i in range(n - 1, -1, -1):
            digit = (arr[i][key] // digit_place) % 10
            count[digit] -= 1
            output[count[digit]] = arr[i]

        return output

    max_key = max(item[key] for item in arr)
    digit_place = 1
    while max_key // digit_place > 0:
        arr = counting_sort_on_digit(arr, digit_place, reverse)
        digit_place *= 10

    data[start:end+1] = arr
    return data

@timeit
def bucketSort(data, key, start=0, end=None, reverse=False):
    if end is None:
        end = len(data) - 1
    arr = data[start:end+1]
    n = len(arr)

    # Create buckets
    buckets = [[] for _ in range(n)]

    # Distribute into buckets
    for item in arr:
        index = int(n * item[key])
        if index == n:
            index = n - 1  # Edge case for value == 1.0
        buckets[index].append(item)

    # Sort each bucket using built-in sorted for simplicity, respecting reverse
    for i in range(n):
        buckets[i] = sorted(buckets[i], key=lambda x: x[key], reverse=reverse)

    # Concatenate all buckets
    sorted_arr = []
    if reverse:
        # If descending, concatenate buckets from high to low
        for i in reversed(range(n)):
            sorted_arr.extend(buckets[i])
    else:
        for i in range(n):
            sorted_arr.extend(buckets[i])

    data[start:end+1] = sorted_arr
    return data


@timeit
def heapSort(data, key, start=0, end=None, reverse=False):
    if end is None:
        end = len(data) - 1
    arr = data

    def heapify(arr, n, i, key, reverse):
        largest = i
        left = 2 * i + 1
        right = 2 * i + 2

        def cmp(a, b):
            return a > b if not reverse else a < b

        if left < n and cmp(arr[left][key], arr[largest][key]):
            largest = left
        if right < n and cmp(arr[right][key], arr[largest][key]):
            largest = right

        if largest != i:
            arr[i], arr[largest] = arr[largest], arr[i]
            heapify(arr, n, largest, key, reverse)

    n = end - start + 1

    # Build heap
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i + start, key, reverse)

    # Extract elements
    for i in range(n - 1, 0, -1):
        arr[start], arr[start + i] = arr[start + i], arr[start]
        heapify(arr, i, start, key, reverse)

    return arr

@timeit
def shellSort(data, key, start=0, end=None, reverse=False):
    if end is None:
        end = len(data) - 1
    arr = data

    n = end - start + 1

    gap = n // 2
    while gap > 0:
        for i in range(start + gap, start + n):
            temp = arr[i]
            j = i

            while j >= start + gap and (
                (arr[j - gap][key] > temp[key] and not reverse) or
                (arr[j - gap][key] < temp[key] and reverse)
            ):
                arr[j] = arr[j - gap]
                j -= gap
            arr[j] = temp
        gap //= 2

    return arr


if __name__ == "__main__":
    data = [
        {"id":0.7,"name":"attack"},
        {"id":0.1,"name":"black"},
        {"id":0.9,"name":"classroom"},
        {"id":0.3,"name":"death"},
        
    ]
    
    sorted, _ = shellSort(data,key="id",reverse=True)
    for d in sorted:
        print(d)
