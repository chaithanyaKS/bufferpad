import sys
import curses
from sys import stdout
from dataclasses import dataclass

from blessed import Terminal
from pygments import highlight
from pygments.formatter import Formatter
from pygments.formatters import Terminal256Formatter
from pygments.lexers import get_lexer_for_filename
from pygments.token import Token

from ds.buffer import Buffer
from settings import WELCOME_MESSAGE, MAXIMUM_BUFFERS


class WindowNoAttachedBufferException(Exception):
    pass


class CursesFormatter(Formatter):
    def __init__(self, win):
        super().__init__()
        self.win = win

        # Map pygments token types to curses color pairs
        self.style_map = {
            Token.Keyword: curses.color_pair(1),
            Token.Name: curses.color_pair(2),
            Token.Literal.String: curses.color_pair(3),
            Token.Comment: curses.color_pair(4),
            Token.Operator: curses.color_pair(5),
            Token.Literal.Number: curses.color_pair(6),
            Token.Text: curses.color_pair(0),
        }

        # Init colors (can map more if needed)
        curses.init_pair(1, curses.COLOR_BLUE, -1)  # keywords
        curses.init_pair(2, curses.COLOR_WHITE, -1)  # names
        curses.init_pair(3, curses.COLOR_GREEN, -1)  # strings
        curses.init_pair(4, curses.COLOR_CYAN, -1)  # comments
        curses.init_pair(5, curses.COLOR_MAGENTA, -1)  # operators
        curses.init_pair(6, curses.COLOR_YELLOW, -1)  # numbers

    def format(self, tokensource, outfile):
        y, x = 0, 0
        height, width = self.win.getmaxyx()
        for ttype, value in tokensource:
            attr = self._get_attr(ttype)
            for ch in value:
                if ch == "\n":
                    y += 1
                    x = 0
                else:
                    if y < height and x < width:
                        self.win.addstr(y, x, ch, attr)
                    x += 1

    def _get_attr(self, ttype):
        # Walk up token hierarchy until a match is found
        while ttype not in self.style_map and ttype.parent is not None:
            ttype = ttype.parent
        return self.style_map.get(ttype, curses.color_pair(0))


@dataclass()
class Window:
    term: Terminal
    buffer: Buffer | None
    cursor_x: int
    cursor_y: int
    offset_x: int
    offset_y: int

    def display_data(self):
        assert self.buffer is not None, WindowNoAttachedBufferException
        data = self.buffer.content

        lexer = get_lexer_for_filename(self.buffer.file_path)
        formatter = Terminal256Formatter()
        formatted_data = highlight(data, lexer, formatter)
        height, width = self.term.height, self.term.width
        x, y = 0, 0
        buf = []

        for ch in formatted_data:
            if ch == "\n":
                sys.stdout.write("".join(buf))
                if y < height - 1:
                    sys.stdout.write("\r\n")
                sys.stdout.flush()
                buf.clear()
                y += 1
                x = 0
            elif ch == "\t":
                buf.append(" " * 4)
                x += 4
            else:
                if y < height:
                    buf.append(ch)
                    x += 1
            if y >= height:
                break

        # flush any remaining text
        if buf:
            sys.stdout.write("".join(buf))
            sys.stdout.flush()

        self.cursor_x = x
        self.cursor_y = y

    def display_welcome_screen(self) -> None:
        h = self.term.height
        w = self.term.width

        middle = (h // 2) - 4

        whispaces = (w // 2) - (len(WELCOME_MESSAGE) // 2)

        for line in range(h):
            stdout.write("~")
            if line == middle:
                stdout.write(" " * whispaces + WELCOME_MESSAGE)
            stdout.write("\r\n")

        stdout.write(self.term.move_xy(0, 0))
        stdout.flush()
