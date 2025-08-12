import curses
from ds.window import Window
from ds.buffer import Buffer
from settings import WELCOME_MESSAGE


class Editor:
    screen: curses.window
    active_window: Window
    buffers: list[Buffer]

    def __init__(self, init_scr: curses.window) -> None:
        curses.noecho()
        curses.cbreak()
        curses.curs_set(1)
        self.screen = init_scr
        self.buffers = []
        self.active_window = Window(init_scr.derwin(0,0), None, 0, 0, 0, 0)

    def display_welcome_scren(self) -> None:
        w, h =  curses.COLS - 1, curses.LINES - 1

        middle = (h // 2) - 4
        whitespaces = (w // 2 ) - (len(WELCOME_MESSAGE) // 2)

        for line in range(h):
            self.active_window.win.addstr(line, 0, "~")
            if line == middle:
                self.active_window.win.addstr(line, whitespaces, WELCOME_MESSAGE)
        

        self.active_window.win.move(0,0)
        self.active_window.win.refresh()
        self.active_window.win.getch()

