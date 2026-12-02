def is_prime(n):
    # By definition, integers less than 2 are not prime
    if n < 2:
        return False

    # Check if n is divisible by any number from 2 to sqrt(n)
    if n == 2:
        return True

    if n % 2 == 0:
        return False

    # Check odd divisors from 3 to sqrt(n)
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2

    return True