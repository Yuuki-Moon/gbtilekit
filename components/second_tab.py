"""Second tab UI."""

from nicegui import ui

from logic import handle_uploaded_file


def render() -> None:
    ui.label('Second tab content')
    ui.upload(on_upload=lambda e: handle_uploaded_file(e.name))
