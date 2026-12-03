from PyQt6.QtCore import Qt, QDate, QDateTime, QTime
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDateTimeEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from core.theme_manager import _resolve_theme_tokens
from database.category_repository import get_all_categories
from ui.silent_message_box import SilentMessageBox as QMessageBox
from core.settings_manager import load_settings


class TaskDialog(QDialog):
    """Task editor that inherits TaskForge's currently active application theme."""

    def __init__(self, parent=None, task=None):
        super().__init__(parent)
        self.task = task

        self.setObjectName("appRoot")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Edit Task" if task is not None else "Create New Task")
        self.setMinimumWidth(620)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 22)
        main_layout.setSpacing(17)

        # Header uses the shared TaskForge typography selectors.
        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)

        title_label = QLabel("Edit task" if task is not None else "Create a task")
        title_label.setObjectName("pageTitle")

        subtitle_label = QLabel(
            "Update the details of this task."
            if task is not None
            else "Add the details and organize your next task."
        )
        subtitle_label.setObjectName("pageSubtitle")
        subtitle_label.setWordWrap(True)

        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        main_layout.addLayout(header_layout)

        form = QFormLayout()
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(13)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter task title")
        self.title_input.setMinimumHeight(38)
        form.addRow("Title", self.title_input)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Describe your task...")
        self.description_input.setFixedHeight(92)
        form.addRow("Description", self.description_input)

        # Keep all three task scores together in one row.
        scores_widget = QWidget()
        scores_layout = QHBoxLayout(scores_widget)
        scores_layout.setContentsMargins(0, 0, 0, 0)
        scores_layout.setSpacing(12)

        self.importance_input = self._make_score_box()
        self.urgency_input = self._make_score_box()
        self.difficulty_input = self._make_score_box()

        for label_text, spin_box in (
            ("Importance", self.importance_input),
            ("Urgency", self.urgency_input),
            ("Difficulty", self.difficulty_input),
        ):
            column = QVBoxLayout()
            column.setSpacing(5)
            label = QLabel(label_text)
            label.setObjectName("statTitle")
            column.addWidget(label)
            column.addWidget(spin_box)
            scores_layout.addLayout(column, 1)

        form.addRow("Priority", scores_widget)

        deadline_widget = QWidget()
        deadline_layout = QHBoxLayout(deadline_widget)
        deadline_layout.setContentsMargins(0, 0, 0, 0)
        deadline_layout.setSpacing(12)

        self.deadline_checkbox = QCheckBox("Set deadline")
        self.deadline_input = QDateTimeEdit()
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.deadline_input.setDateTime(QDateTime.currentDateTime())
        self.deadline_input.setMinimumHeight(38)
        self.deadline_input.setMinimumWidth(210)
        self.deadline_input.setEnabled(False)

        self.deadline_checkbox.toggled.connect(self.deadline_input.setEnabled)
        deadline_layout.addWidget(self.deadline_checkbox)
        deadline_layout.addWidget(self.deadline_input, 1)
        form.addRow("Deadline", deadline_widget)

        self.status_input = QComboBox()
        self.status_input.addItem("New", "new")
        self.status_input.addItem("In Progress", "in_progress")
        self.status_input.addItem("Completed", "completed")
        self.status_input.setMinimumHeight(38)
        form.addRow("Status", self.status_input)

        self.category_input = QComboBox()
        self.category_input.addItem("No category", None)
        for category in get_all_categories():
            self.category_input.addItem(category[1], category[0])
        self.category_input.setMinimumHeight(38)
        form.addRow("Category", self.category_input)

        main_layout.addLayout(form)

        # Standard button object names are defined by the shared stylesheet.
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        save_button = buttons.button(QDialogButtonBox.StandardButton.Save)
        cancel_button = buttons.button(QDialogButtonBox.StandardButton.Cancel)

        if save_button is not None:
            save_button.setText("Save task")
            save_button.setObjectName("primaryButton")
            save_button.setMinimumWidth(110)
        if cancel_button is not None:
            cancel_button.setText("Cancel")
            cancel_button.setObjectName("secondaryButton")
            cancel_button.setMinimumWidth(100)

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        main_layout.addWidget(buttons)

        if task is not None:
            self._load_task(task)

        self._inherit_active_theme(parent)
        theme_settings = self._find_settings(parent)

        tokens = _resolve_theme_tokens(
            theme_settings.get("theme", "dark"),
            theme_settings.get("custom_colors", {}),
        )
        font_family = str(theme_settings.get("font_family") or "Segoe UI").replace('"', "").strip()

        form_fields = (
            self.title_input,
            self.description_input,
            scores_widget,
            deadline_widget,
            self.status_input,
            self.category_input,
        )

        for field in form_fields:
            label = form.labelForField(field)
            if label is not None:
                label.setStyleSheet(
                    f'color: {tokens["text_secondary"]}; '
                    f'background: transparent; '
                    f'font-family: "{font_family}", "Segoe UI", sans-serif;'
                )


        self.title_input.setFocus()

    @staticmethod
    def _make_score_box() -> QSpinBox:
        box = QSpinBox()
        box.setRange(1, 10)
        box.setValue(5)
        box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        box.setMinimumHeight(38)
        return box

    @staticmethod
    def _find_settings(parent) -> dict:
        current = parent
        while current is not None:
            settings = getattr(current, "settings", None)
            if isinstance(settings, dict) and settings:
                return settings
            current = current.parentWidget() if hasattr(current, "parentWidget") else None
        return load_settings()

    def _inherit_active_theme(self, parent) -> None:
        """Inherit the already-transformed stylesheet from the owning window."""
        current = parent
        while current is not None:
            stylesheet = current.styleSheet().strip()
            if stylesheet:
                self.setStyleSheet(stylesheet)
                return

            central_widget = getattr(current, "centralWidget", None)
            if callable(central_widget):
                central = central_widget()
                if central is not None and central.styleSheet().strip():
                    self.setStyleSheet(central.styleSheet())
                    return

            current = current.parentWidget()

        # Если диалог открыт без родительского окна — трансформируем APP_STYLESHEET напрямую
        from core.theme_manager import transform_stylesheet
        from ui.styles import APP_STYLESHEET

        settings = load_settings()
        self.setStyleSheet(
            transform_stylesheet(
                APP_STYLESHEET,
                theme=settings["theme"],
                accent_color=settings["accent_color"],
                text_scale=settings["text_scale"],
                custom_colors=settings.get("custom_colors"),
                font_family=settings.get("font_family"),
                border_radius=settings.get("border_radius"),
            )
        )


    def _load_task(self, task: tuple) -> None:
        self.title_input.setText(task[1] or "")
        self.description_input.setPlainText(task[2] or "")
        self.importance_input.setValue(int(task[3] or 5))
        self.urgency_input.setValue(int(task[4] or 5))
        self.difficulty_input.setValue(int(task[5] or 5))

        deadline = task[6]
        if deadline:
            parsed_datetime = QDateTime.fromString(
                deadline,
                "yyyy-MM-dd HH:mm",
            )

            # Backward compatibility with deadlines stored as YYYY-MM-DD.
            if not parsed_datetime.isValid():
                old_date = QDate.fromString(deadline, "yyyy-MM-dd")
                if old_date.isValid():
                    parsed_datetime = QDateTime(old_date, QTime(0, 0))

            if parsed_datetime.isValid():
                self.deadline_input.setDateTime(parsed_datetime)
                self.deadline_checkbox.setChecked(True)

        status_index = self.status_input.findData(task[7])
        if status_index >= 0:
            self.status_input.setCurrentIndex(status_index)

        category_id = task[8] if len(task) > 8 else None
        category_index = self.category_input.findData(category_id)
        self.category_input.setCurrentIndex(
            category_index if category_index >= 0 else 0
        )

    def validate_and_accept(self) -> None:
        if not self.title_input.text().strip():
            QMessageBox.warning(
                self,
                "Invalid Task",
                "Task title cannot be empty.",
            )
            self.title_input.setFocus()
            return
        self.accept()

    def get_data(self) -> dict:
        deadline = None
        if self.deadline_checkbox.isChecked():
            deadline = self.deadline_input.dateTime().toString(
                "yyyy-MM-dd HH:mm"
            )

        return {
            "title": self.title_input.text().strip(),
            "description": self.description_input.toPlainText().strip() or None,
            "importance": self.importance_input.value(),
            "urgency": self.urgency_input.value(),
            "difficulty": self.difficulty_input.value(),
            "deadline": deadline,
            "status": self.status_input.currentData(),
            "category_id": self.category_input.currentData(),
        }
