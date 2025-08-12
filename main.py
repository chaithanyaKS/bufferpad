import curses
from curses import wrapper

from ds.editor import Editor

def main(stdscr: curses.window):
    editor = Editor(stdscr)

    editor.display_welcome_scren()

    curses.endwin()


if __name__ == '__main__':
    wrapper(main)
