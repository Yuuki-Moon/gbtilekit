"""Project model — the .gbdk-designer.json tool-project file."""

import json
import os
from pathlib import Path


class Tileset:
    def __init__(self, name: str, png_dir: str = '', kind: str = 'background') -> None:
        self.name = name
        self.kind = kind
        self.png_dir = png_dir

    def to_dict(self) -> dict:
        return {'name': self.name, 'kind': self.kind, 'png_dir': self.png_dir}

    @classmethod
    def from_dict(cls, data: dict) -> 'Tileset':
        return cls(
            name=data['name'],
            kind=data.get('kind', 'background'),
            png_dir=data.get('png_dir', ''),
        )


class Project:
    def __init__(self, name: str = 'Untitled') -> None:
        self.name = name
        self.tilesets: list[Tileset] = []

    def to_dict(self) -> dict:
        return {
            'name': self.name,
            'tilesets': [ts.to_dict() for ts in self.tilesets],
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Project':
        project = cls(name=data.get('name', 'Untitled'))
        for ts_data in data.get('tilesets', []):
            project.tilesets.append(Tileset.from_dict(ts_data))
        return project

    def save(self, path: Path | str) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(path.name + '.tmp')
        with open(temp, 'w', encoding='utf-8') as file:
            json.dump(self.to_dict(), file, indent=4)
        os.replace(temp, path)
        return path

    @classmethod
    def load(cls, path: Path | str) -> 'Project':
        with open(path, encoding='utf-8') as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError(f'Invalid project file: {path}')
        return cls.from_dict(data)
