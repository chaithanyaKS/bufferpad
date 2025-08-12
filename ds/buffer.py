from dataclasses import dataclass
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
    id: int
    content: GapBuffer
    file_path: str
    is_read_only: bool
    is_updated: bool

    def __init__(self) -> None:
        self.id = 0
        self.content = GapBuffer()
        self.file_path = ""
        self.is_read_only = False
        self.is_updated = False

    def write_to_disk(self) -> None:
        assert self.file_path != "",  MissingFilePathException
        assert self.is_updated, BufferNotUpdatedException
        assert not self.is_read_only, BufferReadOnlyException

        with open(self.file_path, "w") as fp:
            fp.write(self.content.stringify())

    def read_from_file(self, file_path:str) -> None:
        assert file_path != "",  MissingFilePathException

        self.file_path = file_path
        with open(self.file_path, "r") as fp:
            data = fp.read()

        self.content.add(data)



