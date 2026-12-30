import math
import random
from typing import Callable

import numpy
from scipy.special import erfinv

CHUNK_SIZE = 10_000


def _normal(mean: float, std: float, value: float) -> float:
    # Converts a uniform [0, 1] value to a normal distribution with given mean and std
    return mean + std * numpy.sqrt(2) * erfinv(2 * value - 1)


class Seeder:
    def __init__(self, format: str = 'txt', seed: int = 42):
        self.format = format  # could upgrade for DB writes later
        self.random_seed = seed

    def _clear(self) -> None:
        # Specific to storage backend (file, db, etc)
        raise NotImplementedError()

    def _write(self, chunk: list[float]) -> None:
        # Specific to storage backend (file, db, etc)
        raise NotImplementedError()

    def seed(self, n: int = 1_000_000, transform: Callable | None = None):
        numpy.random.seed(self.random_seed)
        random.seed(self.random_seed)
        self._clear()

        # write in chunks of 10k at a time
        for i in range(0, n, CHUNK_SIZE):
            chunk_size = min(CHUNK_SIZE, n - i)

            # generate the sequential values, and the transform shoudl randomise them if necessary. Otherwise, cannot ever know the sequential value
            # chunk = numpy.random.rand(chunk_size)
            chunk = list(range(i, i + chunk_size))
            if transform:
                chunk = [transform(x) for x in chunk]

            self._write(chunk)


class TxtSeeder(Seeder):
    def __init__(self, seed: int = 42):
        super().__init__(format='txt', seed=seed)

    def _write(self, chunk: list[float]) -> None:
        with open('data.txt', 'a') as f:
            f.write('\n'.join([str(x) for x in chunk]) + '\n')

    def _clear(self) -> None:
        open('data.txt', 'w').close()


class DbSeeder(Seeder):
    def __init__(self, seed: int = 42):
        super().__init__(format='db', seed=seed)

    def _write(self, chunk: list[float]) -> None:
        pass

    def _clear(self) -> None:
        pass


if __name__ == '__main__':
    TxtSeeder().seed(n=10_000_000, transform=lambda x: _normal(mean=0, std=1, value=x))
