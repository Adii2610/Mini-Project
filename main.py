import os 
from pathlib import Path

user_input = input("Input your folder path: ")

folder = Path(user_input)

groups = {}

if os.path.isdir(folder):
    for file in folder.iterdir():
        if file.is_file():
            extension = file.suffix

            if extension not in groups:
                groups[extension] = []

            groups[extension].append(file)

    for extension, file in groups.items():
        print(extension, len(file))
