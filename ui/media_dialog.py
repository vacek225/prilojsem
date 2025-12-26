from PyQt6 import QtCore, QtGui, QtWidgets


class Ui_MediaDialog(object):
    def setupUi(self, MediaDialog):
        MediaDialog.setObjectName("MediaDialog")
        MediaDialog.resize(500, 400)

        # Основной layout
        self.verticalLayout = QtWidgets.QVBoxLayout(MediaDialog)
        self.verticalLayout.setObjectName("verticalLayout")

        # Группа основной информации
        self.infoGroup = QtWidgets.QGroupBox(parent=MediaDialog)
        self.infoGroup.setTitle("Основная информация")

        self.gridLayout = QtWidgets.QGridLayout(self.infoGroup)

        # Название
        self.titleLabel = QtWidgets.QLabel(parent=self.infoGroup)
        self.titleLabel.setText("Название:")
        self.gridLayout.addWidget(self.titleLabel, 0, 0, 1, 1)

        self.titleEdit = QtWidgets.QLineEdit(parent=self.infoGroup)
        self.gridLayout.addWidget(self.titleEdit, 0, 1, 1, 1)

        # Тип
        self.typeLabel = QtWidgets.QLabel(parent=self.infoGroup)
        self.typeLabel.setText("Тип:")
        self.gridLayout.addWidget(self.typeLabel, 1, 0, 1, 1)

        self.typeCombo = QtWidgets.QComboBox(parent=self.infoGroup)
        self.gridLayout.addWidget(self.typeCombo, 1, 1, 1, 1)

        # Статус
        self.statusLabel = QtWidgets.QLabel(parent=self.infoGroup)
        self.statusLabel.setText("Статус:")
        self.gridLayout.addWidget(self.statusLabel, 2, 0, 1, 1)

        self.statusCombo = QtWidgets.QComboBox(parent=self.infoGroup)
        self.statusCombo.addItem("Не просмотрено")
        self.statusCombo.addItem("В процессе")
        self.statusCombo.addItem("Просмотрено")
        self.statusCombo.addItem("Отложено")
        self.gridLayout.addWidget(self.statusCombo, 2, 1, 1, 1)

        # Рейтинг
        self.ratingLabel = QtWidgets.QLabel(parent=self.infoGroup)
        self.ratingLabel.setText("Рейтинг:")
        self.gridLayout.addWidget(self.ratingLabel, 3, 0, 1, 1)

        self.ratingLayout = QtWidgets.QHBoxLayout()
        self.ratingSpin = QtWidgets.QSpinBox(parent=self.infoGroup)
        self.ratingSpin.setMinimum(0)
        self.ratingSpin.setMaximum(10)
        self.ratingLayout.addWidget(self.ratingSpin)

        self.ratingText = QtWidgets.QLabel(parent=self.infoGroup)
        self.ratingText.setText("/10")
        self.ratingLayout.addWidget(self.ratingText)

        self.gridLayout.addLayout(self.ratingLayout, 3, 1, 1, 1)

        self.verticalLayout.addWidget(self.infoGroup)

        # Группа файлов
        self.fileGroup = QtWidgets.QGroupBox(parent=MediaDialog)
        self.fileGroup.setTitle("Файлы")

        self.fileGrid = QtWidgets.QGridLayout(self.fileGroup)

        # Файл медиа
        self.fileLabel = QtWidgets.QLabel(parent=self.fileGroup)
        self.fileLabel.setText("Файл медиа:")
        self.fileGrid.addWidget(self.fileLabel, 0, 0, 1, 1)

        self.fileLayout = QtWidgets.QHBoxLayout()
        self.fileEdit = QtWidgets.QLineEdit(parent=self.fileGroup)
        self.fileLayout.addWidget(self.fileEdit)

        self.browseFileButton = QtWidgets.QPushButton(parent=self.fileGroup)
        self.browseFileButton.setText("Обзор...")
        self.fileLayout.addWidget(self.browseFileButton)

        self.fileGrid.addLayout(self.fileLayout, 0, 1, 1, 1)

        # Обложка
        self.coverLabel = QtWidgets.QLabel(parent=self.fileGroup)
        self.coverLabel.setText("Обложка:")
        self.fileGrid.addWidget(self.coverLabel, 1, 0, 1, 1)

        self.coverLayout = QtWidgets.QHBoxLayout()
        self.coverEdit = QtWidgets.QLineEdit(parent=self.fileGroup)
        self.coverLayout.addWidget(self.coverEdit)

        self.browseCoverButton = QtWidgets.QPushButton(parent=self.fileGroup)
        self.browseCoverButton.setText("Обзор...")
        self.coverLayout.addWidget(self.browseCoverButton)

        self.fileGrid.addLayout(self.coverLayout, 1, 1, 1, 1)

        self.verticalLayout.addWidget(self.fileGroup)

        # Заметки
        self.notesLabel = QtWidgets.QLabel(parent=MediaDialog)
        self.notesLabel.setText("Заметки:")
        self.verticalLayout.addWidget(self.notesLabel)

        self.notesEdit = QtWidgets.QTextEdit(parent=MediaDialog)
        self.verticalLayout.addWidget(self.notesEdit)

        # Кнопки
        self.buttonLayout = QtWidgets.QHBoxLayout()

        self.saveButton = QtWidgets.QPushButton(parent=MediaDialog)
        self.saveButton.setText("Сохранить")
        self.buttonLayout.addWidget(self.saveButton)

        self.cancelButton = QtWidgets.QPushButton(parent=MediaDialog)
        self.cancelButton.setText("Отмена")
        self.buttonLayout.addWidget(self.cancelButton)

        self.verticalLayout.addLayout(self.buttonLayout)

        # Применяем layout
        QtCore.QMetaObject.connectSlotsByName(MediaDialog)