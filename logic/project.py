"""Project model — the .gbdk-designer.json tool-project file."""

import json
import os
from pathlib import Path


def _to_relative(png_dir: str, base_dir: Path) -> str:
    """Return ``png_dir`` relative to ``base_dir`` when it is absolute.

    Already-relative or non-convertible (different drive) paths are returned
    unchanged so an on-disk path never has to be a sibling-relative `..` path.
    """
    if not png_dir:
        return png_dir
    path = Path(png_dir)
    if not path.is_absolute():
        return png_dir
    try:
        return os.path.relpath(path, base_dir)
    except ValueError:
        return png_dir


def _to_absolute(png_dir: str, base_dir: Path) -> str:
    """Resolve a possibly-relative ``png_dir`` against ``base_dir``.

    Absolute paths (e.g. from an older project file) pass through unchanged;
    the empty default stays empty.
    """
    if not png_dir:
        return png_dir
    path = Path(png_dir)
    if path.is_absolute():
        return png_dir
    return str((base_dir / path).resolve())


class Tileset:
    def __init__(self, name: str, png_dir: str = '', kind: str = 'background') -> None:
        self.name = name
        self.kind = kind
        self.png_dir = png_dir

    def to_dict(self, base_dir: Path | None = None) -> dict:
        png_dir = _to_relative(self.png_dir, base_dir) if base_dir is not None else self.png_dir
        return {'name': self.name, 'kind': self.kind, 'png_dir': png_dir}

    @classmethod
    def from_dict(cls, data: dict, base_dir: Path | None = None) -> 'Tileset':
        png_dir = data.get('png_dir', '')
        if base_dir is not None:
            png_dir = _to_absolute(png_dir, base_dir)
        return cls(
            name=data['name'],
            kind=data.get('kind', 'background'),
            png_dir=png_dir,
        )


class Project:
    def __init__(self, name: str = 'Untitled') -> None:
        self.name = name
        self.tilesets: list[Tileset] = []
        self.project_file: Path | None = None

    def to_dict(self, base_dir: Path | None = None) -> dict:
        return {
            'name': self.name,
            'tilesets': [ts.to_dict(base_dir) for ts in self.tilesets],
        }

    @classmethod
    def from_dict(cls, data: dict, base_dir: Path | None = None) -> 'Project':
        project = cls(name=data.get('name', 'Untitled'))
        for ts_data in data.get('tilesets', []):
            project.tilesets.append(Tileset.from_dict(ts_data, base_dir))
        return project

    def save(self, path: Path | str) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(path.name + '.tmp')
        with open(temp, 'w', encoding='utf-8') as file:
            json.dump(self.to_dict(base_dir=path.parent), file, indent=4)
        os.replace(temp, path)
        self.project_file = path
        return path

    @classmethod
    def load(cls, path: Path | str) -> 'Project':
        path = Path(path)
        with open(path, encoding='utf-8') as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError(f'Invalid project file: {path}')
        project = cls.from_dict(data, base_dir=path.parent)
        project.project_file = path
        return project
