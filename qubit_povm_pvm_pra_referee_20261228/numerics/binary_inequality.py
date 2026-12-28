"""Local and relabeled-PR maxima of the inequality of Kleinmann, Vertesi and Cabello,
sum_{k,x,y=0,1} (-1)^(k+x+y) p(k,k|x,y) <= 1, for three outcomes per setting.
Both maxima equal 1, so the two-setting theorem gives qubit maximum 1."""
from fractions import Fraction as F
from itertools import product
d = 3
c = {(x, y, a, b): (F((-1)**(a + x + y)) if a == b < 2 else F(0))
     for x, y in product((0, 1), repeat=2) for a, b in product(range(d), repeat=2)}
local = max(sum(c[x, y, a[x], b[y]] for x, y in product((0, 1), repeat=2))
            for a in product(range(d), repeat=2) for b in product(range(d), repeat=2))
pairs = list(product(range(d), repeat=2))
boxes = [s for s in product((0, 1), repeat=4) if sum(s) % 2]        # anticorrelated input pairs
best = max(sum(c[x, y, a[x][i], b[y][i ^ box[2*x + y]]] for x, y in product((0, 1), repeat=2) for i in (0, 1)) / 2
           for box in boxes for a in product(pairs, repeat=2) for b in product(pairs, repeat=2))
print("local maximum", local, " relabeled PR maximum", best)
assert local == best == 1 and len(boxes) == 8
