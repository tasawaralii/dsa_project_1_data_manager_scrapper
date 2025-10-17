from algorithms.sorting import bubbleSort,selectionSort,insertionSort,mergeSort

SORTING_ALGORITHMS = {
    "bubble": bubbleSort,
    "selection": selectionSort,
    "insertion": insertionSort,
    "merge": mergeSort
}

def multi_column_sort(data, keys, algorithm="merge"):
    if not keys:
        return data
    key, order = keys[0]
    reverse = (order == "desc")
    
    sort_func = SORTING_ALGORITHMS[algorithm]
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