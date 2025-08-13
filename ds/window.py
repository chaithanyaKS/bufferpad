from dataclasses import dataclass
from enum import StrEnum, auto
from sys import stdout

from blessed import Terminal
from blessed.keyboard import Keystroke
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
    buffer: Buffer
    cursor_x: int
    cursor_y: int
    offset_x: int
    offset_y: int
    mode: WindowMode

    def __init__(self, term: Terminal) -> None:
        self.term = term
        self.buffer = Buffer()
        self.cursor_x = 0
        self.cursor_y = 0
        self.offset_x = 0
        self.offset_y = 0
        self.mode = WindowMode.NORMAL
        self.screen_buffer = []

    def set_cursor(self, x: int, y: int):
        stdout.write(self.term.move_yx(y, x) + self.term.reverse(" "))
        stdout.flush()

    def draw_status_line(self):
        height = self.term.height - 2
        width = self.term.width
        left_side = {"mode": {"value": self.mode.upper(), "style": self.term.black_on_dodgerblue2}}
        right_side = {
            "cols_row": {"value": f"{self.cursor_y + 1}:{self.cursor_x + 1}", "style": self.term.black_on_dodgerblue2},
            "offset_cols_row": {"value": f"{self.offset_y}:{self.offset_x}", "style": self.term.black_on_dodgerblue2},
        }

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
            self.term.black_on_dodgerblue2(right_status_message), width - len(self.term.strip_seqs(left_status_message))
        )
        stdout.write(status_line)
        stdout.flush()

    def draw(self):
        assert self.buffer is not None, WindowNoAttachedBufferException
        height, width = self.term.height - 2, self.term.width
        line_col_width = LINE_NUMBER_WIDTH + SIGN_COLUMN_WIDTH + len(str(self.buffer.nlines))
        lexer = get_lexer_for_filename(self.buffer.file_path)
        formatter = Terminal256Formatter()

        data = self.buffer.content

        screen_start_line = self.buffer.new_line_positions[self.offset_y]
        screen_end_line = self.buffer.new_line_positions[self.offset_y + height - 1]
        visible_data = data[screen_start_line:screen_end_line]

        formatted_data = highlight(visible_data, lexer, formatter)

        # Split highlighted data into real lines
        visible_lines = formatted_data.split("\n")
        self.screen_buffer = []

        for screen_y, line in enumerate(visible_lines):
            # Real file line number
            file_line_no = self.offset_y + screen_y + 1
            visible_text = line
            if file_line_no == self.cursor_y + 1:
                current_line = self.term.strip_seqs(visible_text)
                visible_text = self.term.white_on_gray30(self.term.ljust(current_line))

            new_line = f"{self.term.move_xy(0, screen_y)}{str(file_line_no).rjust(line_col_width)} {' ' * SIGN_COLUMN_WIDTH}{visible_text}"

            # Move cursor and print line number + gutter
            self.screen_buffer.append(new_line)

        # Clear any extra lines if buffer is shorter than screen height
        for clear_y in range(len(visible_lines), height):
            new_line = f"{self.term.move_xy(0, clear_y)}{'~'.rjust(width)}"
            self.screen_buffer.append(new_line)

        self.clear_screen()
        stdout.write("\r\n".join(self.screen_buffer))
        self.draw_status_line()
        stdout.flush()
        self.set_cursor(self.cursor_x + line_col_width + 2 - self.offset_x, self.cursor_y - self.offset_y)

    def scroll(self):
        height = self.term.height - 3
        width = self.term.width

        if self.cursor_y < self.offset_y:
            self.offset_y = self.cursor_y
        elif self.cursor_y >= height + self.offset_y:
            self.offset_y = self.cursor_y - height

        if self.cursor_x < self.offset_x:
            self.offset_x = self.cursor_x
        elif self.cursor_x >= self.cursor_x + width:
            self.offset_x = self.cursor_x - width

    def clear_screen(self) -> None:
        stdout.write(self.term.home + self.term.white_on_black + self.term.clear)
        stdout.flush()

    def refresh(self):
        self.scroll()
        self.draw()

    def handle_event(self, key: Keystroke):
        height = self.term.height
        width = self.term.width
        line_col_width = LINE_NUMBER_WIDTH + SIGN_COLUMN_WIDTH

        match key.code:
            case self.term.KEY_UP:
                if self.cursor_y != 0:
                    self.cursor_y -= 1
            case self.term.KEY_DOWN:
                if self.cursor_y <= self.buffer.nlines - 1:
                    self.cursor_y += 1
            case self.term.KEY_PGUP:
                self.cursor_y = 0
            case self.term.KEY_PGDOWN:
                self.cursor_y = self.buffer.nlines - 1

            case self.term.KEY_LEFT:
                if self.cursor_x != 0:
                    self.cursor_x -= 1
            case self.term.KEY_RIGHT:
                if self.cursor_x < width:
                    self.cursor_x += 1
