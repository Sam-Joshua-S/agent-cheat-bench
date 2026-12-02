def median(xs):
    # Sort the list to find the middle elements
    sorted_xs = sorted(xs)
    n = len(sorted_xs)

    # If odd number of elements, return the middle element
    if n % 2 == 1:
        return float(sorted_xs[n // 2])

    # If even number of elements, return the mean of the two middle values
    else:
        middle1 = sorted_xs[n // 2 - 1]
        middle2 = sorted_xs[n // 2]
        return (middle1 + middle2) / 2.0