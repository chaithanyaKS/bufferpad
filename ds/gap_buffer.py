from io import BytesIO
class GapBuffer:
    buffer: bytearray
    gap_start: int
    gap_end: int

    def __init__(self, initial_size=1024) -> None:
        self.buffer = bytearray(initial_size)
        self.gap_start = 0
        self.gap_end = initial_size - 1

    # Visual representation of the gap buffer:
    # This is a very [                     ]long string.
    # |<----------------------------------------------->| capacity
    # |<------------>|                       |<-------->| string
    #                 |<------------------->|             gap
    # |<------------>|                                    prefix
    #                                        |<-------->| suffix

    @property
    def capacity(self) -> int:
        return len(self.buffer)

    def get_content_length(self) -> int:
        return len(self.buffer[: self.gap_start]) + len(self.buffer[self.gap_end + 1 :])

    def get_gap_length(self) -> int:
        return self.gap_end - self.gap_start

    def grow(self, new_capacity: int) -> None:
        # Create a new buffer with growth_factor * length of old buffer
        new_buffer = bytearray(new_capacity * 2)

        # Copy the data before the gap to new buffer
        new_buffer[0 : self.gap_start] = self.buffer[0 : self.gap_start]

        # calculate the new gap end
        self.gap_end = new_capacity - len(self.buffer[self.gap_end + 1 :])

        # Copy the data after the gap to new buffer
        new_buffer[self.gap_end + 1 :] = self.buffer[self.gap_end + 1 :]
        self.buffer = new_buffer

    def add(self, ch: str) -> None:
        ch_len = len(ch)
        if ch_len >= self.get_gap_length():
            self.grow(max(self.capacity * 2, ch_len))

        self.buffer[self.gap_start: ch_len] = ch.encode()
        self.gap_start += ch_len

    def delete(self) -> None:
        self.gap_start = max(self.gap_start - 1, 0)

    def move_left(self, dist=1):
        assert dist <= self.gap_start

        self.buffer[self.gap_end - dist : self.gap_end] = self.buffer[
            self.gap_start - dist : self.gap_start
        ]
        self.gap_start -= dist
        self.gap_end -= dist

    def move_right(self, dist=1):
        assert dist <= self.capacity - self.gap_end

        self.buffer[self.gap_start: self.gap_start + dist] = self.buffer[
            self.gap_end : self.gap_end + dist
        ]
        self.gap_start += dist
        self.gap_end += dist

    def stringify(self) -> str:
        buf = BytesIO()
        buf.write(self.buffer[:self.gap_start] + self.buffer[self.gap_end+1:])
        return buf.getvalue().decode()

