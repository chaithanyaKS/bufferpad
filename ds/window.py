import curses
from ds.buffer import Buffer
from dataclasses import dataclass

@dataclass()
class Window:
    win: curses.window
    buffer: Buffer | None
    cursor_x: int
    cursor_y: int
    offset_x: int
    offset_y: int


