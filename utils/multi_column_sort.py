from algorithms.sorting import (bubbleSort,selectionSort,insertionSort,mergeSort,
                                quickSort,countSort,radixSort,bucketSort,heapSort,shellSort)
from utils.exceptions import UnsupportedDataTypeError


SORTING_ALGORITHMS = {
    "bubble": bubbleSort,
    "selection": selectionSort,
    "insertion": insertionSort,
    "merge": mergeSort,
    "quick": quickSort,
    "count": countSort,
    "radix" :radixSort,
    "bucket": bucketSort,
    "heap": heapSort,
    "shell": shellSort
}

NON_COMPARISON_ALGOS = {"count", "radix", "bucket"}

def multi_column_sort(data, keys, algorithm="merge"):
    if not keys:
        return data
    key, order = keys[0]
    reverse = (order.lower() == "desc")
    # print(f"reverse {reverse}: {order}")
    
    sort_func = SORTING_ALGORITHMS[algorithm]
    
    first_val = data[0][key]
    if algorithm in NON_COMPARISON_ALGOS and not isinstance(first_val, (int, float)):
        
        raise UnsupportedDataTypeError(
            f"The algorithm '{algorithm}' cannot sort non-numeric data in column '{key}'."
        )
    
    
    sorted, time = sort_func(data, key, reverse=reverse)
    
    if len(key) > 1:
        grouped = []
        start = 0
        n = len(sorted)
        for i in range(1, n + 1):
            if i == n or sorted[i][key] != sorted[start][key]:
                subgroup = sorted[start:i]
                if len(subgroup) > 1:
                    subgroup = multi_column_sort(subgroup, keys[1:], algorithm)
                    # print(subgroup)
                grouped.extend(subgroup)
                start = i
        sorted = grouped
    
    
    return sorted