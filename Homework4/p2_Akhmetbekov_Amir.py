# Homework 4 - Problem 2
# Functional Programming
# Amir Akhmetbekov

from itertools import islice, filterfalse
from functools import reduce
from p1_Akhmetbekov_Amir import rnd_gen


# Part A - Tuple Generator
def gen_rndtup(m):
    numbers = rnd_gen(1, -1)

    while True:
        a = next(numbers) % m
        b = next(numbers) % m

        if a > b:
            a, b = b, a

        yield a, b


def main():
    # Part A
    print("Part A:")
    print(list(islice(gen_rndtup(10), 8)))

    # Part B
    print("\nPart B:")
    result_b = islice(
        filterfalse(
            lambda t: t[0] + t[1] < 6,
            gen_rndtup(10)
        ),
        8
    )
    print(list(result_b))

    # Part C
    print("\nPart C:")

    seq_a = (x % 101 for x in rnd_gen(1, -1))
    seq_b = (x % 101 for x in rnd_gen(2, -1))

    pairs = ((a, b) for a, b in zip(seq_a, seq_b) if a <= b)

    result_c = []

    for pair in islice(pairs, 8):
        result_c.append(pair)

    print(result_c)

    # Part D
    print("\nPart D:")

    result_d = islice(
        filter(
            lambda x: x % 13 == 0,
            map(lambda x: x % 101, rnd_gen(1, -1))
        ),
        10
    )

    print(list(result_d))

    # Part E
    print("\nPart E:")

    pairs = islice(
        filter(
            lambda t: t[0] + t[1] >= 5,
            gen_rndtup(m=10)
        ),
        10
    )

    result_e = reduce(
        lambda a, b: tuple(map(lambda x, y: x + y, a, b)),
        pairs,
        (0, 0)
    )

    print(result_e)


if __name__ == "__main__":
    main()
