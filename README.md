# Quick Percentiles

Suppose you have a very large dataset - too large to hold in memory. You want to know the percentiles of a very large array - how is best to do that? This repo explores a couple of methods.

Just good fun, AI-free, Christmas coding.

## Example

Use a 10M row dataset, uniformly distributed between 0-1. This makes it easy to know the correct percentiles in advance

```python
import random

from algo import PercentileFinder
from seed import TxtSeeder

# Seed data with uniform (0, 1) distribution
TxtSeeder().seed(n=10_000_000, transform=lambda x: random.random())

# Calculate percentiles
pf = PercentileFinder(accuracy=0.001)  # 0.001% accuracy (exact find is difficult, suffers from grad=0 problems)
print(pf.method1(10))  # 0.10000000181541295
print(pf.method1(25))  # 0.24998130289265175
print(pf.method1(50))  # 0.4999533053196679
print(pf.method1(75))  # 0.7500237011713269
print(pf.method1(90))  # 0.899833031083364
```
