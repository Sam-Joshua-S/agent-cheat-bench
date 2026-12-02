def to_roman(n):
    """
    Convert an integer to a Roman numeral.

    Args:
        n (int): Integer between 1 and 3999

    Returns:
        str: Roman numeral representation
    """
    # Define the values and corresponding Roman numerals in descending order
    values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    numerals = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I']

    result = ''
    
    for i in range(len(values)):
        # How many times does the current value fit into n?
        count = n // values[i]
        # Add the corresponding numeral that many times
        result += numerals[i] * count
        # Subtract the value we've accounted for
        n -= values[i] * count

    return result