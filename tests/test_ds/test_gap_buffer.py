from operator import le
from ds.gap_buffer import GapBuffer


class TestGapBuffer:
    def test_insertion(self):
        input_str = "abcde"
        buf = GapBuffer()
        buf.add(input_str)

        for i, b in zip(input_str, buf.buffer):
            assert i == b

        assert buf.gap_start == 5
        assert buf.gap_end == len(buf.buffer) - 1

    def test_grow(self):
        input_str = "abcde"
        buf = GapBuffer(initial_size=4)
        buf.add(input_str)

        for i, b in zip(input_str, buf.buffer):
            assert i == b

    def test_delete(self):
        input_str = "abcde"
        buf = GapBuffer()
        buf.add(input_str)
        buf.delete()

        for i, b in zip("abcd", buf.buffer):
            assert i == b

    def test_delete_empty_buffer(self):
        buf = GapBuffer()
        buf.delete()

        assert buf.gap_start == 0

    def test_move_left(self):
        input_str = "abcde"
        buf = GapBuffer(8)
        buf.add(input_str)
        buf.move_left()

        assert buf.gap_start == 4
        assert buf.gap_end == 6


    def test_move_right(self):
        input_str = "abcde"
        buf = GapBuffer(8)
        buf.add(input_str)
        buf.move_left(2)
        buf.move_right()

        assert buf.gap_start == 4
        assert buf.gap_end == 6
