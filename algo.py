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
        try:
            value = next(data_gen)
        except StopIteration as exc:
            raise ValueError("Dataset is empty") from exc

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

        if percentile < 0 or percentile > 100:
            raise ValueError("Percentile must be between 0 and 100")
        elif percentile == 0:
            return self.min
        elif percentile == 100:
            return self.max

        estimate = self.min + (self.max - self.min) * (percentile / 100)
        allowable_error = int(self.accuracy / 100 * self.count)
        target_count = percentile / 100 * self.count
        allowable_count_range = (
            int(target_count - allowable_error),
            int(target_count + allowable_error) + 1,
        )

        # Track a low/high bracket in (value -> below_count) space.
        # This gives us a stable interpolation target and avoids grad=0 stalls.
        low_value = self.min
        low_count = 0
        high_value = self.max
        high_count = self.count
        best_estimate = estimate
        best_distance = self.count

        for _ in range(100):
            # now verify that the estimate is valid by iterating again and counting the numbers above/below the estimate
            below_count = 0
            for value in self._file_data_generator():
                if value < estimate:
                    below_count += 1

            distance = abs(below_count - target_count)
            if distance < best_distance:
                best_distance = distance
                best_estimate = estimate

            if allowable_count_range[0] <= below_count <= allowable_count_range[1]:
                return estimate

            # Need to refine our estimate
            if below_count < allowable_count_range[0]:
                if estimate >= low_value:
                    low_value = estimate
                    low_count = below_count
            else:
                if estimate <= high_value:
                    high_value = estimate
                    high_count = below_count

            if high_value <= low_value:
                return best_estimate

            # Interpolate within the bracket.
            if high_count != low_count:
                next_estimate = low_value + (target_count - low_count) * (
                    (high_value - low_value) / (high_count - low_count)
                )
            else:
                next_estimate = (low_value + high_value) / 2

            # Keep estimate inside bracket and force movement if interpolation stalls.
            next_estimate = min(high_value, max(low_value, next_estimate))
            if next_estimate == estimate:
                next_estimate = (low_value + high_value) / 2
                if next_estimate == estimate:
                    return best_estimate

            estimate = next_estimate

        return best_estimate


if __name__ == "__main__":
    pf = PercentileFinder(accuracy=0.001)
    print(pf.method1(50))
