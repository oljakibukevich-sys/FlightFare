import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from interface import MainWindow
from PySide6.QtGui import QFont

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))

    try:
        window = MainWindow()
        window.showMaximized()

        sys.exit(app.exec())

    except Exception as error:
        QMessageBox.critical(
            None,
            "Помилка запуску",
            str(error)
        )