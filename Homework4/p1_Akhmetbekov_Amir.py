# -*- coding: utf-8 -*-
"""
Created on Sat Dec  5 15:52:24 2026

@author: Amir
"""
# Homework 4 - Problem 1
# Random Number Generator
# Amir Akhmetbekov

# LCG constants
M = 2**32
A = 22695477
C = 1


# Part A - Iterator Class
class RndSeq:
    def __init__(self, x0, n):
        self.x = x0
        self.n = n
        self.count = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.n >= 0 and self.count >= self.n:
            raise StopIteration

        self.x = (A * self.x + C) % M
        self.count += 1

        return self.x


# Part B - Generator
def rnd_gen(x0, n):
    x = x0
    count = 0

    while n < 0 or count < n:
        x = (A * x + C) % M
        yield x
        count += 1


def main():
    print("Part A - Iterator Class:")
    print(list(RndSeq(2, 10)))

    print("\nPart B - Generator:")
    print(list(rnd_gen(2, 10)))


if __name__ == "__main__":
    main()
