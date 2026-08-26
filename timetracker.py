#!/usr/bin/env python3
"""Нативный трекер задач для Ubuntu (GTK 4)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import GLib, Gtk


@dataclass
class Task:
    name: str
    seconds: int = 0
    button: Gtk.Button | None = None


def format_duration(seconds: int) -> str:
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


class TimeTracker(Gtk.Application):
    def __init__(self) -> None:
        super().__init__(application_id="io.github.timetracker")
        self.tasks: list[Task] = []
        self.active_task: Task | None = None
        self.total_seconds = 0
        self.total_label: Gtk.Label | None = None
        self.task_box: Gtk.Box | None = None
        self.window: Gtk.ApplicationWindow | None = None

    def do_activate(self) -> None:
        if self.window:
            self.window.present()
            return

        self.window = Gtk.ApplicationWindow(application=self, title="Трекер времени")
        self.window.set_default_size(300, 570)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        root.set_margin_top(12)
        root.set_margin_bottom(12)
        root.set_margin_start(12)
        root.set_margin_end(12)
        self.window.set_child(root)

        task_scroller = Gtk.ScrolledWindow(vexpand=True)
        self.task_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        task_scroller.set_child(self.task_box)
        root.append(task_scroller)

        self.entry = Gtk.Entry(placeholder_text="Название задачи")
        self.entry.connect("activate", self._create_task)
        root.append(self.entry)
        create_button = Gtk.Button(label="Создать задачу")
        create_button.connect("clicked", self._create_task)
        root.append(create_button)
        self.total_label = Gtk.Label(label="Пройдено времени: 00:00:00", xalign=0)
        root.append(self.total_label)

        self.add_task("Обед")
        self.add_task("Перерыв")
        self.window.connect("close-request", self._save_report)
        GLib.timeout_add_seconds(1, self._tick)
        self.window.present()

    def add_task(self, name: str) -> None:
        name = name.strip()
        if not name:
            return
        task = Task(name=name)
        button = Gtk.Button()
        button.set_halign(Gtk.Align.FILL)
        button.connect("clicked", self._activate_task, task)
        right_click = Gtk.GestureClick(button=3)
        right_click.connect("released", self._add_subtask, task)
        button.add_controller(right_click)
        task.button = button
        self.tasks.append(task)
        self.task_box.append(button)
        self._update_task_label(task)

    def _create_task(self, *_args: object) -> None:
        self.add_task(self.entry.get_text())
        self.entry.set_text("")

    def _add_subtask(self, _gesture: Gtk.GestureClick, _presses: int,
                     _x: float, _y: float, parent: Task) -> None:
        self.add_task(f"Подзадача: {parent.name}")

    def _activate_task(self, _button: Gtk.Button, task: Task) -> None:
        self.active_task = task
        for item in self.tasks:
            item.button.remove_css_class("suggested-action")
        task.button.add_css_class("suggested-action")

    def _tick(self) -> bool:
        if not self.active_task:
            return True
        self.total_seconds += 1
        self.active_task.seconds += 1
        self._update_task_label(self.active_task)
        self.total_label.set_text(f"Пройдено времени: {format_duration(self.total_seconds)}")
        return True

    @staticmethod
    def _update_task_label(task: Task) -> None:
        task.button.set_label(f"{task.name}  |  {format_duration(task.seconds)}")

    def _save_report(self, *_args: object) -> bool:
        lines = [datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        lines.extend(f"{task.name} | {format_duration(task.seconds)}" for task in self.tasks)
        lines.append("")
        with (Path.cwd() / "трудозатраты.txt").open("a", encoding="utf-8") as output:
            output.write("\n".join(lines) + "\n")
        return False


if __name__ == "__main__":
    raise SystemExit(TimeTracker().run())
