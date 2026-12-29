import numpy


class PercentileFinder:
    # The n-th percentile is the value where n% of the data is below it and (100 - n) % is above it

    def __init__(self, accuracy: float = 0.1):
        # data is too big to hold in memory - we must read at runtime
        self.accuracy = accuracy  # the % we are allowed to deviate by e.g. 0.1 would mean that, on a dataset with 1000 elements, we can be off by 0.1% i.e. 1 element out
        self.max = None
        self.min = None
        self.sum = 0
        self.count = 0

    # we use a generator function that yields single values sequentially
    def _file_data_generator(self):
        with open('data.txt', 'r') as f:
            for line in f:
                yield float(line.strip())

    def _db_data_generator(self):
        # Query out 10k results at a time, feed them in sequentially
        pass

    def method1(self, percentile: float) -> float:
        # Do a first-pass. Calcualte the min/max, keep track of the count and mean. Use this info to iteratively narrow down the range for the percentile calculation
        if not 0 <= percentile <= 100:
            raise ValueError("Percentile must be between 0 and 100")

        data_gen = self._file_data_generator()
        value = next(data_gen)
        self.max = value
        self.min = value
        self.sum = value
        self.count = 1

        for value in data_gen:
            if value > self.max:
                self.max = value

            if value < self.min:
                self.min = value

            self.sum += value
            self.count += 1

        # As a first pass, estimate that the data is uniformly distributed
        self.mean = self.sum / self.count

        estimate = self.min + (self.max - self.min) * (percentile / 100)
        results = []
        allowable_error = int(self.accuracy / 100 * self.count)
        allowable_count_range = (int(percentile / 100 * self.count - allowable_error), int(percentile / 100 * self.count + allowable_error) + 1)

        while True:
            # now verify that the estimate is valid by iterating again and counting the numbers above/below the estimate
            below_count, above_count = 0, 0
            for value in self._file_data_generator():
                if value < estimate:
                    below_count += 1
                else:
                    above_count += 1

            estimated_percentile = below_count / self.count * 100
            results.append((estimate, below_count, above_count, estimated_percentile))

            for result in results:
                print(result)

            if allowable_count_range[0] <= below_count <= allowable_count_range[1]:
                return estimate

            # Need to refine our estimate
            if len(results) < 2:
                # cannot interpolate from real results, take another guess (scaled by the first result)
                estimate = self.min + percentile / estimated_percentile * (self.max - self.min) * (percentile / 100)
            else:
                # fit based on all results so far using linear interpolation
                # For whatever reason, fitting based on ALL results always seemed to plateau. Using final two makes it iteratively better?
                if (results[-1][1] - results[-2][1]) == 0:
                    grad = 0
                else:
                    grad = (results[-1][0] - results[-2][0]) / (results[-1][1] - results[-2][1])

                intercept = results[-1][0] - grad * results[-1][1]
                estimate = grad * allowable_count_range[0] + intercept


if __name__ == "__main__":
    pf = PercentileFinder(accuracy=0.001)
    print(pf.method1(50))
