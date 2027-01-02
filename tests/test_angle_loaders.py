"""Check small guarded phase layers without the competition binary."""

from itertools import product
import unittest

from scripts.angle_loaders import compress_phases


def simulate(text, wires, bits):
    state = list(wires)
    phase = 0
    for line in text.splitlines():
        gate, first, second, *condition = line.split()
        a, b = int(first[1:]), int(second[1:])
        if gate == 'CX' and not condition:
            state[b] ^= state[a]
        elif gate == 'CZ' and len(condition) == 2 and condition[0] == 'if':
            phase ^= bits[int(condition[1][1:])] & state[a] & state[b]
        else:
            raise AssertionError(f'Unexpected operation: {line}')
    return state, phase


class CompressPhasesTest(unittest.TestCase):
    def check_layer(self, text, width, expected_length):
        result = compress_phases(text)
        self.assertEqual(len(result.splitlines()), expected_length)
        for wires in product((0, 1), repeat=width):
            for bits in product((0, 1), repeat=2):
                self.assertEqual(simulate(result, wires, bits), simulate(text, wires, bits),
                                 (wires, bits, result))

    def test_shared_targets_restore_the_pivot(self):
        layer = '\n'.join(f'CZ q{i} q{j} if b1' for i in range(3) for j in range(3, 7))
        self.check_layer(layer, 7, 8)

    def test_duplicate_edges_cancel_in_either_order(self):
        self.check_layer('CZ q0 q1 if b0\nCZ q1 q0 if b0', 2, 0)
        self.check_layer('CZ q0 q1 if b0\nCZ q0 q1 if b0\nCZ q0 q1 if b0', 2, 1)

    def test_different_guards_do_not_cancel(self):
        self.check_layer('CZ q0 q1 if b0\nCZ q0 q1 if b1', 2, 2)

    def test_intervening_wire_change_splits_layers(self):
        self.check_layer('CZ q0 q1 if b0\nCX q2 q0\nCZ q0 q1 if b0', 3, 3)
