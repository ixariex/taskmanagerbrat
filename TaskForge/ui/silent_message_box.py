from PyQt6.QtWidgets import QMessageBox as QtMessageBox

from core.settings_manager import load_settings
from core.theme_manager import transform_stylesheet
from ui.dialog_theme import DIALOG_STYLESHEET


class SilentMessageBox:
    StandardButton = QtMessageBox.StandardButton

    @staticmethod
    def _resolve_settings(parent) -> dict:
        current = parent
        while current is not None:
            settings = getattr(current, "settings", None)
            if isinstance(settings, dict) and settings:
                return settings
            current = current.parentWidget() if hasattr(current, "parentWidget") else None
        return load_settings()

    @staticmethod
    def _show(
        parent,
        title,
        text,
        buttons,
        default_button
    ):
        message_box = QtMessageBox(parent)

        message_box.setIcon(QtMessageBox.Icon.NoIcon)
        message_box.setWindowTitle(title)
        message_box.setText(str(text))
        message_box.setStandardButtons(buttons)

        settings = SilentMessageBox._resolve_settings(parent)
        styled_qss = transform_stylesheet(
            DIALOG_STYLESHEET,
            theme=settings["theme"],
            accent_color=settings["accent_color"],
            text_scale=settings["text_scale"],
            custom_colors=settings.get("custom_colors"),
            font_family=settings.get("font_family"),
            border_radius=settings.get("border_radius"),
        )
        message_box.setStyleSheet(styled_qss)

        if default_button != QtMessageBox.StandardButton.NoButton:
            message_box.setDefaultButton(default_button)

        return QtMessageBox.StandardButton(message_box.exec())

    @staticmethod
    def information(
        parent,
        title,
        text,
        buttons=QtMessageBox.StandardButton.Ok,
        default_button=QtMessageBox.StandardButton.NoButton
    ):
        return SilentMessageBox._show(
            parent, title, text, buttons, default_button
        )

    @staticmethod
    def warning(
        parent,
        title,
        text,
        buttons=QtMessageBox.StandardButton.Ok,
        default_button=QtMessageBox.StandardButton.NoButton
    ):
        return SilentMessageBox._show(
            parent, title, text, buttons, default_button
        )

    @staticmethod
    def critical(
        parent,
        title,
        text,
        buttons=QtMessageBox.StandardButton.Ok,
        default_button=QtMessageBox.StandardButton.NoButton
    ):
        return SilentMessageBox._show(
            parent, title, text, buttons, default_button
        )

    @staticmethod
    def question(
        parent,
        title,
        text,
        buttons=(
            QtMessageBox.StandardButton.Yes
            | QtMessageBox.StandardButton.No
        ),
        default_button=QtMessageBox.StandardButton.NoButton
    ):
        return SilentMessageBox._show(
            parent, title, text, buttons, default_button
        )
