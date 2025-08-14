from dataclasses import dataclass
from sys import stdout
from ds.gap_buffer import GapBuffer

class MissingFilePathException(Exception):
    pass

class BufferNotUpdatedException(Exception):
    pass

class BufferReadOnlyException(Exception):
    pass

class BufferEmptyContentException(Exception):
    pass

@dataclass()
class Buffer:
    "This represents the contents of the physical file"
    _content: GapBuffer
    file_path: str
    is_read_only: bool
    is_updated: bool
    new_line_positions:list[int]

    @property
    def content(self) -> str:
        return self._content.stringify()

    @property
    def nlines(self) -> int:
        return len(self.new_line_positions)

    def __init__(self, file_path: str = "") -> None:
        self._content = GapBuffer()
        self.file_path = file_path
        self.is_read_only = False
        self.is_updated = False
        self.new_line_positions = []

    def get_nlines(self, no_of_lines: int = 1, offset:int = 0) -> str:
        start_index = offset and self.new_line_positions[offset-1]
        end_index = self.new_line_positions[offset+no_of_lines]
        return self.content[start_index:end_index]

    def write_to_disk(self) -> None:
        assert self.file_path != "",  MissingFilePathException
        assert self.is_updated, BufferNotUpdatedException
        assert not self.is_read_only, BufferReadOnlyException

        with open(self.file_path, "w") as fp:
            fp.write(self._content.stringify())

    @classmethod
    def read_from_file(cls, file_path:str) -> "Buffer":
        assert file_path != "",  MissingFilePathException
        buff = cls(file_path)
        with open(buff.file_path, "r") as fp:
            data = fp.read()

        buff._content.add(data)
        buff.new_line_positions = [i for i, ch in enumerate(data) if ch == "\n"]
        return buff
