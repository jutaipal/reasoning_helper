"""Finite F29 witnesses. Run with python proofs/check_f29.py. No dependencies."""
from collections import Counter
from itertools import product
from unittest import TestCase, main


def counts(s, k):
    return Counter(s[i:i+k] for i in range(len(s)-k+1))


def observation(s):
    return s[0], s[-1], tuple(sorted(counts(s,1).items())), tuple(sorted(counts(s,2).items()))


def collision(samples, observe, target):
    """Return indistinguishable objects with different targets, if found."""
    seen = {}
    for s in samples:
        key = observe(s)
        if key in seen and target(seen[key]) != target(s):
            return seen[key], s
        seen[key] = s
    return None


class Composition(TestCase):
    def test_order(self):
        words = [''.join(s) for s in product('01', repeat=4)]
        t = lambda s: counts(s,3)['001']
        pair = collision(words, observation, t)
        self.assertEqual(pair, ('0010', '0100'))
        self.assertEqual(observation(pair[0]), observation(pair[1]))
        self.assertNotEqual(t(pair[0]), t(pair[1]))
        self.assertIsNone(collision(words, lambda s: tuple(sorted(counts(s,3).items())), t))
        # Near-match. A pair-based target really is determined by those data.
        self.assertIsNone(collision(words, observation, lambda s: counts(s,2)['01']))

    def test_interface(self):
        # Two switches in series. Unpaired logs cannot reveal joint uptime.
        a = ((1,0),(0,1))
        b = ((1,1),(0,0))
        marginal = lambda s: tuple(sum(column) for column in zip(*s))
        uptime = lambda s: sum(x*y for x,y in s)
        self.assertEqual(collision([a,b], marginal, uptime), (a,b))
        self.assertIsNone(collision([a,b], lambda s: tuple(sorted(s)), uptime))


if __name__ == '__main__':
    main()
