def advance_filter(data, filters):
    filtered = []

    for item in data:
        result = None
        
        for idx, filter_condition in enumerate(filters):
            key, condition, value, boolOp = filter_condition
            matched = matchPattern(item[key], value, condition)

            if idx == 0:
                result = matched
            else:
                if boolOp == "and":
                    result = result and matched
                elif boolOp == "or":
                    result = result or matched
                else:
                    raise ValueError(f"Invalid boolOp: {boolOp}")
        
        if result:
            filtered.append(item)

    return filtered

def matchPattern(value, pattern, condition):
    if condition == "equals":
        return value == pattern
    elif condition == "starts_with":
        return value.lower().startswith(pattern.lower())
    elif condition == "ends_with":
        return value.lower().endswith(pattern.lower())
    elif condition == "contains":
        return pattern.lower() in value.lower()
    elif condition == "greater_than":
        if isinstance(value, (int, float)) and isinstance(pattern, (int, float)):
            return value > pattern
        return False
    elif condition == "less_than":
        if isinstance(value, (int, float)) and isinstance(pattern, (int, float)):
            return value < pattern
        return False
    return False