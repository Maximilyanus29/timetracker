#!/usr/bin/env sh
# Устанавливает ярлык и иконку только для текущего пользователя.
set -eu

project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
data_dir=${XDG_DATA_HOME:-"$HOME/.local/share"}
apps_dir="$data_dir/applications"
icons_dir="$data_dir/icons/hicolor/scalable/apps"

mkdir -p "$apps_dir" "$icons_dir"
install -m 644 "$project_dir/io.github.timetracker.desktop" "$apps_dir/io.github.timetracker.desktop"
install -m 644 "$project_dir/io.github.timetracker.svg" "$icons_dir/io.github.timetracker.svg"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$apps_dir"
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    # У пользователя может ещё не существовать index.theme для локальной hicolor.
    gtk-update-icon-cache --force --ignore-theme-index "$data_dir/icons/hicolor"
fi

echo "Трекер времени установлен. Если он уже был открыт в меню, перезапустите оболочку GNOME или выйдите и войдите в сеанс."
