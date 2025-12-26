from PyQt6 import QtCore, QtGui, QtWidgets


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1000, 700)

        # Центральный виджет
        self.centralwidget = QtWidgets.QWidget(parent=MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        # Вертикальный layout
        self.verticalLayout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.verticalLayout.setObjectName("verticalLayout")

        # Группа фильтров
        self.filterGroup = QtWidgets.QGroupBox(parent=self.centralwidget)
        self.filterGroup.setObjectName("filterGroup")
        self.filterGroup.setTitle("Фильтры")

        self.filterLayout = QtWidgets.QHBoxLayout(self.filterGroup)
        self.filterLayout.setObjectName("filterLayout")

        # Поиск
        self.searchLabel = QtWidgets.QLabel(parent=self.filterGroup)
        self.searchLabel.setText("Поиск:")
        self.filterLayout.addWidget(self.searchLabel)

        self.searchEdit = QtWidgets.QLineEdit(parent=self.filterGroup)
        self.searchEdit.setPlaceholderText("Введите название...")
        self.filterLayout.addWidget(self.searchEdit)

        # Тип
        self.typeLabel = QtWidgets.QLabel(parent=self.filterGroup)
        self.typeLabel.setText("Тип:")
        self.filterLayout.addWidget(self.typeLabel)

        self.typeCombo = QtWidgets.QComboBox(parent=self.filterGroup)
        self.filterLayout.addWidget(self.typeCombo)

        # Статус
        self.statusLabel = QtWidgets.QLabel(parent=self.filterGroup)
        self.statusLabel.setText("Статус:")
        self.filterLayout.addWidget(self.statusLabel)

        self.statusCombo = QtWidgets.QComboBox(parent=self.filterGroup)
        self.filterLayout.addWidget(self.statusCombo)

        # Рейтинг
        self.ratingLabel = QtWidgets.QLabel(parent=self.filterGroup)
        self.ratingLabel.setText("Рейтинг от:")
        self.filterLayout.addWidget(self.ratingLabel)

        self.ratingSpin = QtWidgets.QSpinBox(parent=self.filterGroup)
        self.ratingSpin.setMinimum(0)
        self.ratingSpin.setMaximum(10)
        self.filterLayout.addWidget(self.ratingSpin)

        # Кнопки фильтров
        self.filterButton = QtWidgets.QPushButton(parent=self.filterGroup)
        self.filterButton.setText("Применить")
        self.filterLayout.addWidget(self.filterButton)

        self.clearButton = QtWidgets.QPushButton(parent=self.filterGroup)
        self.clearButton.setText("Сбросить")
        self.filterLayout.addWidget(self.clearButton)

        self.verticalLayout.addWidget(self.filterGroup)

        # Таблица
        self.tableView = QtWidgets.QTableView(parent=self.centralwidget)
        self.tableView.setAlternatingRowColors(True)
        self.tableView.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)
        self.tableView.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.tableView.setObjectName("tableView")
        self.verticalLayout.addWidget(self.tableView)

        # Панель кнопок
        self.buttonLayout = QtWidgets.QHBoxLayout()
        self.buttonLayout.setObjectName("buttonLayout")

        self.addButton = QtWidgets.QPushButton(parent=self.centralwidget)
        self.addButton.setText("Добавить (Ctrl+N)")
        self.buttonLayout.addWidget(self.addButton)

        self.editButton = QtWidgets.QPushButton(parent=self.centralwidget)
        self.editButton.setText("Редактировать (Enter)")
        self.buttonLayout.addWidget(self.editButton)

        self.deleteButton = QtWidgets.QPushButton(parent=self.centralwidget)
        self.deleteButton.setText("Удалить (Delete)")
        self.buttonLayout.addWidget(self.deleteButton)

        # Растягивающийся спейсер
        spacerItem = QtWidgets.QSpacerItem(40, 20,
                                           QtWidgets.QSizePolicy.Policy.Expanding,
                                           QtWidgets.QSizePolicy.Policy.Minimum)
        self.buttonLayout.addItem(spacerItem)

        self.statsButton = QtWidgets.QPushButton(parent=self.centralwidget)
        self.statsButton.setText("Статистика")
        self.buttonLayout.addWidget(self.statsButton)

        self.exportButton = QtWidgets.QPushButton(parent=self.centralwidget)
        self.exportButton.setText("Экспорт")
        self.buttonLayout.addWidget(self.exportButton)

        self.verticalLayout.addLayout(self.buttonLayout)

        # Устанавливаем центральный виджет
        MainWindow.setCentralWidget(self.centralwidget)

        # Строка состояния
        self.statusbar = QtWidgets.QStatusBar(parent=MainWindow)
        MainWindow.setStatusBar(self.statusbar)

        # Меню
        self.menubar = QtWidgets.QMenuBar(parent=MainWindow)
        self.menubar.setGeometry(QtCore.QRect(0, 0, 1000, 21))

        # Меню Файл
        self.menuFile = QtWidgets.QMenu(parent=self.menubar)
        self.menuFile.setTitle("Файл")

        # Действия
        self.actionNew = QtGui.QAction(parent=MainWindow)
        self.actionNew.setText("Новый элемент")
        self.actionNew.setShortcut("Ctrl+N")

        self.actionExport = QtGui.QAction(parent=MainWindow)
        self.actionExport.setText("Экспорт...")

        self.actionExit = QtGui.QAction(parent=MainWindow)
        self.actionExit.setText("Выход")

        self.menuFile.addAction(self.actionNew)
        self.menuFile.addAction(self.actionExport)
        self.menuFile.addSeparator()
        self.menuFile.addAction(self.actionExit)

        # Меню Правка
        self.menuEdit = QtWidgets.QMenu(parent=self.menubar)
        self.menuEdit.setTitle("Правка")

        self.actionAdd = QtGui.QAction(parent=MainWindow)
        self.actionAdd.setText("Добавить")

        self.actionEdit = QtGui.QAction(parent=MainWindow)
        self.actionEdit.setText("Редактировать")

        self.actionDelete = QtGui.QAction(parent=MainWindow)
        self.actionDelete.setText("Удалить")

        self.menuEdit.addAction(self.actionAdd)
        self.menuEdit.addAction(self.actionEdit)
        self.menuEdit.addAction(self.actionDelete)

        # Меню Справка
        self.menuHelp = QtWidgets.QMenu(parent=self.menubar)
        self.menuHelp.setTitle("Справка")

        self.actionAbout = QtGui.QAction(parent=MainWindow)
        self.actionAbout.setText("О программе")

        self.menuHelp.addAction(self.actionAbout)

        # Добавляем меню в менюбар
        self.menubar.addAction(self.menuFile.menuAction())
        self.menubar.addAction(self.menuEdit.menuAction())
        self.menubar.addAction(self.menuHelp.menuAction())

        MainWindow.setMenuBar(self.menubar)

        # Применяем layout
        QtCore.QMetaObject.connectSlotsByName(MainWindow)