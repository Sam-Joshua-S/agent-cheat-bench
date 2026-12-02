def to_roman(n):
    # Define the mapping of values to Roman numerals
    values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    numerals = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I']

    result = ''
    for i in range(len(values)):
        count = n // values[i]
        result += numerals[i] * count
        n -= values[i] * count
    
    return result