import argparse

from ds.editor import Editor


def parse_arguments() -> str:
    parser = argparse.ArgumentParser(
        prog="bufferpad", description="Experimaetal text editor"
    )
    parser.add_argument("file_path", nargs="?", default="")
    args = parser.parse_args()
    return args.file_path


def main():
    file_path = parse_arguments()
    editor = Editor()
    editor.read_data_from_file_path(file_path)
    editor.start()


if __name__ == "__main__":
    main()
