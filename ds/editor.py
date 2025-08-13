from sys import stdout
from ds.window import Window
from ds.buffer import Buffer
from settings import MAXIMUM_BUFFERS
import random
from blessed import Terminal


class Editor:
    term: Terminal
    active_window: Window
    buffers: dict[int, Buffer]

    def __init__(self) -> None:
        self.term = Terminal()
        self.buffers = {}
        self.active_window = Window(self.term)

    def clear_screen(self) -> None:
        stdout.write(self.term.home + self.term.white_on_black + self.term.clear)
        stdout.flush()

    def start(self) -> None:
        with self.term.fullscreen(), self.term.raw(), self.term.hidden_cursor():
            self.clear_screen()
            # if self.active_window.buffer is None:
            #     self.active_window.display_welcome_screen()
            # else:
            self.active_window.draw()
            while True:
                val = self.term.inkey()
                if val == "q":
                    break
                self.active_window.handle_event(val)

                self.active_window.refresh()



    def __generate_buffer_ids(self) -> int:
        available_ids = set(range(1, MAXIMUM_BUFFERS + 1)) - set(self.buffers.keys())
        return random.choice(tuple(available_ids))

    def __add_buffer(self, buff: Buffer) -> None:
        buff_id = self.__generate_buffer_ids()
        self.buffers[buff_id] = buff


    def read_data_from_file_path(self, file_path: str) -> None:
        buff = Buffer.read_from_file(file_path)
        self.__add_buffer(buff)
        self.active_window.buffer = buff
        self.active_window.draw()

