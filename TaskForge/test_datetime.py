import sys

from PyQt6.QtCore import QDateTime
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QDateTimeEdit,
)

app = QApplication(sys.argv)

window = QWidget()
layout = QVBoxLayout(window)

deadline_input = QDateTimeEdit()
deadline_input.setCalendarPopup(True)
deadline_input.setDisplayFormat("yyyy-MM-dd HH:mm")
deadline_input.setDateTime(QDateTime.currentDateTime())

layout.addWidget(deadline_input)

window.show()

sys.exit(app.exec())