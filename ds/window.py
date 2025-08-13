from enum import StrEnum, auto
from sys import stdout
from dataclasses import dataclass

from blessed import Terminal
from pygments import highlight
from pygments.formatters import Terminal256Formatter
from pygments.lexers import get_lexer_for_filename

from ds.buffer import Buffer
from settings import (
    LEFT_STATUSLINE_SEPERATOR,
    LINE_NUMBER_WIDTH,
    RELATIVE_LINE_NUMBER,
    RIGHT_STATUSLINE_SEPERATOR,
    SIGN_COLUMN_WIDTH,
)


class WindowNoAttachedBufferException(Exception):
    pass

    from dataclasses import dataclass


class WindowMode(StrEnum):
    NORMAL = auto()
    INSERT = auto()
    VISUAL = auto()


@dataclass()
class Window:
    term: Terminal
    buffer: Buffer | None
    cursor_x: int
    cursor_y: int
    offset_x: int
    offset_y: int
    mode: WindowMode

    def __init__(self, term: Terminal, buffer: Buffer | None) -> None:
        self.term = term
        self.buffer = buffer
        self.cursor_x = 0
        self.cursor_y = 0
        self.offset_x = 0
        self.offset_y = 0
        self.mode = WindowMode.NORMAL

    def draw_status_line(self):
        height = self.term.height - 2
        width = self.term.width
        left_side = {"mode": {"value": self.mode.upper(), "style": self.term.black_on_dodgerblue2}}
        right_side = {"mode": {"value": f"{self.cursor_x}:{self.cursor_y}", "style": self.term.black_on_dodgerblue2}}

        left_side_message = []
        for v in left_side.values():
            left_side_message.append(v["style"](f" {v['value']} "))

        right_side_message = []
        for v in right_side.values():
            right_side_message.append(v["style"](f" {v['value']} "))

        left_status_message = LEFT_STATUSLINE_SEPERATOR.join(left_side_message)
        right_status_message = RIGHT_STATUSLINE_SEPERATOR.join(right_side_message)

        stdout.write(self.term.move_xy(0, height))
        status_line = left_status_message + self.term.rjust(
            right_status_message, width - len(self.term.strip_seqs(left_status_message))
        )
        stdout.write(status_line)
        stdout.write(self.term.move_xy(self.cursor_x, self.cursor_y))
        stdout.flush()

    def display_data(self):
        assert self.buffer is not None, WindowNoAttachedBufferException
        data = self.buffer.content

        lexer = get_lexer_for_filename(self.buffer.file_path)
        formatter = Terminal256Formatter()
        formatted_data = highlight(data, lexer, formatter)

        height, width = self.term.height - 2, self.term.width
        line_col_width = LINE_NUMBER_WIDTH + SIGN_COLUMN_WIDTH

        # Split highlighted data into real lines
        lines = formatted_data.split("\n")

        # Apply vertical scrolling (offset_y)
        visible_lines = lines[self.offset_y : self.offset_y + height]

        for screen_y, line in enumerate(visible_lines):
            # Real file line number
            file_line_no = self.offset_y + screen_y + 1
            # if RELATIVE_LINE_NUMBER:
            #     file_line_no  = abs(file_line_no - height)
            #     file_line_no = file_line_no if file_line_no != 0 else self.offset_y + screen_y + 1

            # Apply horizontal scrolling (offset_x)
            visible_text = line

            # Move cursor and print line number + gutter
            stdout.write(self.term.move_xy(0, screen_y))
            stdout.write(" " + str(file_line_no).rjust(line_col_width))
            stdout.write(" " * SIGN_COLUMN_WIDTH)

            # Print the actual code
            stdout.write(visible_text)

        # Clear any extra lines if buffer is shorter than screen height
        for clear_y in range(len(visible_lines), height):
            stdout.write(self.term.move_xy(0, clear_y))
            stdout.write("~".ljust(width))

        stdout.flush()

        # Update logical cursor position
        self.cursor_y = min(self.cursor_y, len(visible_lines) - 1)
        self.cursor_x = min(self.cursor_x, width - 1)

        # Physically move the terminal cursor to match cursor_x/cursor_y
        stdout.write(self.term.move_xy(self.cursor_x + line_col_width + 2, self.cursor_y))
        stdout.flush()

        self.draw_status_line()
