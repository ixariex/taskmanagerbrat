from datetime import date

from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

from core.settings_manager import TEXT_SCALE_FACTORS, load_settings
from core.theme_manager import _resolve_theme_tokens
from ui.styles import PAGE_COMMON_STYLESHEET, create_stat_card


class DashboardWidget(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("dashboardPage")
        self._last_completion_rate: int = 0

        self.setStyleSheet(PAGE_COMMON_STYLESHEET + """
            QWidget#dashboardPage {
                background-color: #100D16;
                color: #F2EAF9;
            }
            QProgressBar {
                background-color: #382C48;
                border: none;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background-color: #A58AF5;
                border-radius: 4px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)

        header = QVBoxLayout()
        header.setSpacing(4)
        eyebrow = QLabel("TASKFORGE / YOUR WORKSPACE")
        eyebrow.setObjectName("pageEyebrow")
        title = QLabel("Welcome back.")
        title.setObjectName("heroTitle")
        subtitle = QLabel("Here's your productivity overview.")
        subtitle.setObjectName("heroSubtitle")
        header.addWidget(eyebrow)
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(13)
        card, self.total_value = create_stat_card("Total Tasks")
        cards_layout.addWidget(card)
        card, self.progress_value = create_stat_card("In Progress")
        cards_layout.addWidget(card)
        card, self.completed_value = create_stat_card("Completed")
        cards_layout.addWidget(card)
        card, self.overdue_value = create_stat_card("Overdue")
        cards_layout.addWidget(card)
        layout.addLayout(cards_layout)

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(15)

        overview_card = QFrame()
        overview_card.setObjectName("statCard")
        overview_card.setMinimumWidth(190)
        overview_layout = QVBoxLayout(overview_card)
        overview_layout.setContentsMargins(20, 18, 20, 18)
        overview_layout.setSpacing(13)

        overview_title = QLabel("Productivity Overview")
        overview_title.setObjectName("sectionTitle")
        overview_layout.addWidget(overview_title)

        rate_header = QHBoxLayout()
        rate_label = QLabel("Completion rate")
        rate_label.setObjectName("heroSubtitle")

        self.completion_rate_value = QLabel("0%")
        self.completion_rate_value.setProperty("_taskforge_skip_theme", True)
        rate_header.addWidget(rate_label)
        rate_header.addStretch()
        rate_header.addWidget(self.completion_rate_value)
        overview_layout.addLayout(rate_header)

        self.completion_progress = QProgressBar()
        self.completion_progress.setProperty("_taskforge_skip_theme", True)
        self.completion_progress.setRange(0, 100)
        self.completion_progress.setValue(0)
        self.completion_progress.setTextVisible(False)
        self.completion_progress.setFixedHeight(9)
        overview_layout.addWidget(self.completion_progress)

        self.completion_description = QLabel("Create your first task to get started.")
        self.completion_description.setWordWrap(True)
        self.completion_description.setObjectName("heroSubtitle")
        overview_layout.addWidget(self.completion_description)
        overview_layout.addStretch()
        bottom_layout.addWidget(overview_card, 1)

        recent_card = QFrame()
        recent_card.setObjectName("statCard")
        recent_layout = QVBoxLayout(recent_card)
        recent_layout.setContentsMargins(20, 18, 20, 18)
        recent_layout.setSpacing(12)

        recent_header = QHBoxLayout()
        recent_title = QLabel("Recent Tasks")
        recent_title.setObjectName("sectionTitle")
        recent_subtitle = QLabel("Your latest activity")
        recent_subtitle.setObjectName("heroSubtitle")
        recent_header.addWidget(recent_title)
        recent_header.addStretch()
        recent_header.addWidget(recent_subtitle)
        recent_layout.addLayout(recent_header)

        self.recent_list = QListWidget()
        self.recent_list.setMinimumHeight(170)
        self.recent_list.setObjectName("recentList")
        recent_layout.addWidget(self.recent_list)
        bottom_layout.addWidget(recent_card, 2)

        layout.addLayout(bottom_layout)
        layout.addStretch()

        self._update_completion_style(0)

    def _get_active_settings(self) -> dict:
        win = self.window()
        settings = getattr(win, "settings", None)
        if isinstance(settings, dict) and settings:
            return settings
        return load_settings()

    def _update_completion_style(self, rate: int) -> None:
        """Обновляет цвет процента и прогресс-бара по принципу светофора."""
        self._last_completion_rate = rate
        settings = self._get_active_settings()

        tokens = _resolve_theme_tokens(
            settings.get("theme", "dark"),
            settings.get("custom_colors", {}),
        )
        is_light = QColor(tokens["window_bg"]).lightness() > 128

        # Светофор с адаптацией яркости под светлую и тёмную тему
        if rate >= 75:
            status_color = "#1F9D6B" if is_light else "#55C79A"   # Зелёный
        elif rate >= 40:
            status_color = "#C97A1E" if is_light else "#E6A15D"   # Жёлто-оранжевый
        else:
            status_color = "#C83E5B" if is_light else "#E86F88"   # Красный

        font_family = str(settings.get("font_family") or "Segoe UI").replace('"', "").strip()
        scale_factor = float(TEXT_SCALE_FACTORS.get(settings.get("text_scale", "medium"), 1.0))
        font_size = round(22 * scale_factor)

        try:
            base_radius = int(settings.get("border_radius", 8))
        except (TypeError, ValueError):
            base_radius = 8
        bar_radius = 0 if base_radius == 0 else max(1, round(4 * (base_radius / 8.0)))

        self.completion_rate_value.setStyleSheet(
            f'color: {status_color}; '
            f'font-family: "{font_family}", "Segoe UI", sans-serif; '
            f'font-size: {font_size}px; '
            f'font-weight: bold; '
            f'background: transparent;'
        )

        self.completion_progress.setStyleSheet(
            f"QProgressBar {{"
            f"    background-color: {tokens['border_subtle']};"
            f"    border: none;"
            f"    border-radius: {bar_radius}px;"
            f"}}"
            f"QProgressBar::chunk {{"
            f"    background-color: {status_color};"
            f"    border-radius: {bar_radius}px;"
            f"}}"
        )

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._update_completion_style(self._last_completion_rate)

    @staticmethod
    def _is_overdue(task) -> bool:
        return bool(task[6] and task[7] != "completed" and task[6] < date.today().isoformat())

    @staticmethod
    def _format_task(task, display_number: int) -> str:
        deadline = task[6] or "No deadline"
        status = task[7].replace("_", " ").title()
        return f"#{display_number}   {task[1]}   |   {status}   |   Deadline: {deadline}"

    def refresh_data(self, tasks: list) -> None:
        completed = [t for t in tasks if t[7] == "completed"]
        in_progress = [t for t in tasks if t[7] == "in_progress"]
        overdue = [t for t in tasks if self._is_overdue(t)]

        completion_rate = round(len(completed) / len(tasks) * 100) if tasks else 0
        self.completion_rate_value.setText(f"{completion_rate}%")
        self.completion_progress.setValue(completion_rate)
        self._update_completion_style(completion_rate)

        if tasks:
            self.completion_description.setText(f"{len(completed)} of {len(tasks)} tasks completed.")
        else:
            self.completion_description.setText("Create your first task to get started.")

        self.total_value.setText(str(len(tasks)))
        self.progress_value.setText(str(len(in_progress)))
        self.completed_value.setText(str(len(completed)))
        self.overdue_value.setText(str(len(overdue)))

        self.recent_list.clear()
        recent_tasks = sorted(tasks, key=lambda row: row[0], reverse=True)[:5]
        for number, task in enumerate(recent_tasks, start=1):
            self.recent_list.addItem(self._format_task(task, number))
