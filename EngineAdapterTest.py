#!/bin/python
# coding=utf8
import unittest

from EngineAdapter import EngineAdapter


class EngineAdapterTester(unittest.TestCase):
    def test_fen_as_board(self):
        engine = EngineAdapter()
        self.assertEqual(engine.get_fen_as_board(),
                         [['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'], ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],
                          [engine.NO_PIECE] * 8, [engine.NO_PIECE] * 8, [engine.NO_PIECE] * 8, [engine.NO_PIECE] * 8,
                          ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'], ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']])

    def test_piece_on_square(self):
        engine = EngineAdapter()
        self.assertEqual(engine.get_piece_on_square("a1"), 'R')
        self.assertEqual(engine.get_piece_on_square("b1"), 'N')
        self.assertEqual(engine.get_piece_on_square("c1"), 'B')
        self.assertEqual(engine.get_piece_on_square("d1"), 'Q')
        self.assertEqual(engine.get_piece_on_square("e1"), 'K')
        self.assertEqual(engine.get_piece_on_square("f1"), 'B')
        self.assertEqual(engine.get_piece_on_square("g1"), 'N')
        self.assertEqual(engine.get_piece_on_square("h1"), 'R')
        self.assertEqual(engine.get_piece_on_square("a2"), 'P')
        self.assertEqual(engine.get_piece_on_square("b2"), 'P')
        self.assertEqual(engine.get_piece_on_square("g7"), 'p')
        self.assertEqual(engine.get_piece_on_square("h7"), 'p')
        self.assertEqual(engine.get_piece_on_square("a8"), 'r')
        self.assertEqual(engine.get_piece_on_square("h8"), 'r')


if __name__ == '__main__':
    unittest.main()
