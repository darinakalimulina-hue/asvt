"""
Главное приложение симулятора логических вентилей (PyQt5 версия)
"""

import sys
import json
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QMessageBox, QFileDialog, QMenu, QGraphicsScene,
    QGraphicsView, QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsLineItem,
    QGraphicsTextItem, QGraphicsItem, QFrame, QTableWidget, QTableWidgetItem,
    QDialog, QHeaderView
)
from PyQt5.QtCore import Qt, QPointF, QRectF
from PyQt5.QtGui import QColor, QPen, QBrush, QFont, QCursor, QPainter
from logic_gates import (
    ANDGate, ORGate, NOTGate, NANDGate, NORGate, XORGate, XNORGate,
    InputGate, OutputGate
)
from simulator import Simulator


class GateItem(QGraphicsRectItem):
    """Графический элемент вентиля"""
    
    def __init__(self, gate, app):
        super().__init__()
        self.gate = gate
        self.app = app
        self.setRect(0, 0, gate.width, gate.height)
        self.setPos(gate.x, gate.y)
        
        # Цвета для разных типов вентилей
        colors = {
            "AND": QColor(52, 152, 219), "OR": QColor(155, 89, 182), 
            "NOT": QColor(231, 76, 60), "NAND": QColor(26, 188, 156),
            "NOR": QColor(243, 156, 18), "XOR": QColor(230, 126, 34),
            "XNOR": QColor(22, 160, 133), "INPUT": QColor(46, 204, 113),
            "OUTPUT": QColor(192, 57, 43)
        }
        bg_color = colors.get(gate.gate_type, QColor(149, 165, 166))
        
        self.setBrush(QBrush(bg_color))
        self.setPen(QPen(QColor(44, 62, 80), 2))
        
        # Делаем элемент перемещаемым и выбираемым
        self.setFlag(QGraphicsItem.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges, True)
        
        # Текст
        self.text_item = QGraphicsTextItem(self)
        self.update_text()
        self.text_item.setDefaultTextColor(QColor(255, 255, 255))
        self.text_item.setFont(QFont("Arial", 10, QFont.Bold))
        self.text_item.setPos((gate.width - self.text_item.boundingRect().width()) / 2,
                             (gate.height - self.text_item.boundingRect().height()) / 2)
    
    def update_text(self):
        """Обновить текст вентиля"""
        label = self.gate.get_label()
        if self.gate.gate_type == "INPUT":
            label = f"IN\n{'1' if self.gate.value else '0'}"
        elif self.gate.gate_type == "OUTPUT":
            if self.gate.output is None:
                label = "OUT\n?"
            else:
                label = f"OUT\n{'1' if self.gate.output else '0'}"
        self.text_item.setPlainText(label)
        # Центрировать текст
        text_rect = self.text_item.boundingRect()
        self.text_item.setPos((self.gate.width - text_rect.width()) / 2,
                             (self.gate.height - text_rect.height()) / 2)
    
    def itemChange(self, change, value):
        """Обработка изменений позиции"""
        if change == QGraphicsItem.ItemPositionChange:
            # Обновить позицию вентиля
            self.gate.x = value.x()
            self.gate.y = value.y()
            self.app.update_connections()
        return super().itemChange(change, value)


class LogicGateSimulator(QMainWindow):
    """Главное приложение симулятора"""
    
    def __init__(self):
        super().__init__()
        self.simulator = Simulator()
        self.selected_gate_type = None
        self.gate_items = {}  # Словарь gate -> GateItem
        self.connection_items = []  # Список линий соединений
        self.connecting = False
        self.connection_start_gate = None
        self.temp_line = None
        self.gate_counter = {
            "AND": 0, "OR": 0, "NOT": 0, "NAND": 0, 
            "NOR": 0, "XOR": 0, "XNOR": 0, "INPUT": 0, "OUTPUT": 0
        }
        
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Logic Gate Simulator")
        self.setGeometry(100, 100, 1200, 800)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Панель инструментов
        toolbar = QFrame()
        toolbar.setStyleSheet("background-color: #3c3c3c; padding: 5px;")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(10, 5, 10, 5)
        
        # Кнопки вентилей
        gates_label = QLabel("Вентили:")
        gates_label.setStyleSheet("color: white; font-weight: bold;")
        toolbar_layout.addWidget(gates_label)
        
        gate_types = [
            ("AND", ANDGate), ("OR", ORGate), ("NOT", NOTGate),
            ("NAND", NANDGate), ("NOR", NORGate), ("XOR", XORGate),
            ("XNOR", XNORGate)
        ]
        
        for name, _ in gate_types:
            btn = QPushButton(name)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #4a4a4a;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    border-radius: 3px;
                }
                QPushButton:hover {
                    background-color: #5a5a5a;
                }
            """)
            btn.clicked.connect(lambda checked, n=name: self.select_gate_type(n))
            toolbar_layout.addWidget(btn)
        
        toolbar_layout.addSpacing(20)
        
        # Кнопки входа/выхода
        io_label = QLabel("Вход/Выход:")
        io_label.setStyleSheet("color: white; font-weight: bold;")
        toolbar_layout.addWidget(io_label)
        
        input_btn = QPushButton("INPUT")
        input_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d7a2d;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3d8a3d;
            }
        """)
        input_btn.clicked.connect(lambda: self.select_gate_type("INPUT"))
        toolbar_layout.addWidget(input_btn)
        
        output_btn = QPushButton("OUTPUT")
        output_btn.setStyleSheet("""
            QPushButton {
                background-color: #7a2d2d;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #8a3d3d;
            }
        """)
        output_btn.clicked.connect(lambda: self.select_gate_type("OUTPUT"))
        toolbar_layout.addWidget(output_btn)
        
        toolbar_layout.addStretch()
        
        # Кнопки управления
        connect_btn = QPushButton("Соединить")
        connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a6fa5;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #5a7fb5;
            }
        """)
        connect_btn.clicked.connect(self.toggle_connect_mode)
        toolbar_layout.addWidget(connect_btn)
        
        simulate_btn = QPushButton("Симулировать")
        simulate_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a9a5a;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #6aaa6a;
            }
        """)
        simulate_btn.clicked.connect(self.run_simulation)
        toolbar_layout.addWidget(simulate_btn)
        
        clear_btn = QPushButton("Очистить")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #9a5a5a;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #aa6a6a;
            }
        """)
        clear_btn.clicked.connect(self.clear_canvas)
        toolbar_layout.addWidget(clear_btn)
        
        truth_table_btn = QPushButton("Таблица истинности")
        truth_table_btn.setStyleSheet("""
            QPushButton {
                background-color: #8e44ad;
                color: white;
                border: none;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #9e54bd;
            }
        """)
        truth_table_btn.clicked.connect(self.show_truth_table)
        toolbar_layout.addWidget(truth_table_btn)
        
        layout.addWidget(toolbar)
        
        # Graphics View для схемы
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(0, 0, 2000, 2000)
        self.scene.setBackgroundBrush(QColor(240, 240, 240))
        
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setDragMode(QGraphicsView.RubberBandDrag)
        self.view.mousePressEvent = self.view_mouse_press
        self.view.mouseMoveEvent = self.view_mouse_move
        self.view.mouseReleaseEvent = self.view_mouse_release
        layout.addWidget(self.view)
        
        # Статусная строка
        self.status_label = QLabel("Готов")
        self.status_label.setStyleSheet("background-color: #3c3c3c; color: white; padding: 5px;")
        layout.addWidget(self.status_label)
        
        # Меню
        menubar = self.menuBar()
        file_menu = menubar.addMenu("Файл")
        file_menu.addAction("Сохранить", self.save_circuit)
        file_menu.addAction("Загрузить", self.load_circuit)
        file_menu.addSeparator()
        file_menu.addAction("Выход", self.close)
    
    def view_mouse_press(self, event):
        """Обработка нажатия мыши на view"""
        scene_pos = self.view.mapToScene(event.pos())
        
        if event.button() == Qt.LeftButton:
            if self.connecting:
                gate = self.find_gate_at(scene_pos)
                if gate:
                    pin_type, pin_index = self.find_pin_at(scene_pos, gate)
                    if pin_type == "output" and not self.connection_start_gate:
                        self.connection_start_gate = gate
                        self.status_label.setText("Теперь кликните на входной пин")
                    elif pin_type == "input" and self.connection_start_gate:
                        if self.connection_start_gate != gate:
                            to_input_index = pin_index
                            self.simulator.connect(self.connection_start_gate, gate, to_input_index)
                            self.status_label.setText("Соединение создано")
                        self.connecting = False
                        self.connection_start_gate = None
                        self.update_connections()
                        return
                else:
                    self.connecting = False
                    self.connection_start_gate = None
                    self.status_label.setText("Готов")
                    return
            
            if self.selected_gate_type:
                self.place_gate(scene_pos)
                return
        
        # Стандартная обработка для выбора и перемещения
        QGraphicsView.mousePressEvent(self.view, event)
    
    def view_mouse_move(self, event):
        """Обработка движения мыши"""
        if self.connecting and self.connection_start_gate:
            scene_pos = self.view.mapToScene(event.pos())
            start_gate = self.connection_start_gate
            start_x = start_gate.x + start_gate.width
            start_y = start_gate.y + start_gate.height // 2
            
            if self.temp_line:
                self.scene.removeItem(self.temp_line)
            
            pen = QPen(QColor(255, 107, 107), 2, Qt.DashLine)
            self.temp_line = self.scene.addLine(start_x, start_y, scene_pos.x(), scene_pos.y(), pen)
        
        QGraphicsView.mouseMoveEvent(self.view, event)
    
    def view_mouse_release(self, event):
        """Обработка отпускания мыши"""
        if self.temp_line:
            self.scene.removeItem(self.temp_line)
            self.temp_line = None
        QGraphicsView.mouseReleaseEvent(self.view, event)
    
    def find_gate_at(self, pos):
        """Найти вентиль в указанной позиции"""
        for gate in self.simulator.gates:
            if (gate.x <= pos.x() <= gate.x + gate.width and
                gate.y <= pos.y() <= gate.y + gate.height):
                return gate
        return None
    
    def find_pin_at(self, pos, gate):
        """Найти пин в указанной позиции"""
        x, y = pos.x(), pos.y()
        
        # Проверить выходной пин (INPUT тоже имеет выходной пин!)
        out_x = gate.x + gate.width
        out_y = gate.y + gate.height // 2
        if abs(x - out_x) < 10 and abs(y - out_y) < 10:
            return ("output", 0)
        
        # Проверить входные пины
        if gate.gate_type != "OUTPUT":
            max_inputs = gate.get_max_inputs()
            if max_inputs > 0:
                pin_spacing = gate.height // (max_inputs + 1)
                for i in range(max_inputs):
                    in_y = gate.y + pin_spacing * (i + 1)
                    if abs(x - gate.x) < 10 and abs(y - in_y) < 10:
                        return ("input", i)
        
        return (None, None)
    
    def select_gate_type(self, gate_type):
        """Выбрать тип вентиля"""
        self.connecting = False
        self.connection_start_gate = None
        self.selected_gate_type = gate_type
        self.status_label.setText(f"Выбран: {gate_type}. Кликните на canvas для размещения")
        self.view.setCursor(QCursor(Qt.CrossCursor))
    
    def place_gate(self, pos):
        """Разместить вентиль"""
        if not self.selected_gate_type:
            return
        
        x, y = pos.x(), pos.y()
        
        gate_classes = {
            "AND": ANDGate, "OR": ORGate, "NOT": NOTGate,
            "NAND": NANDGate, "NOR": NORGate, "XOR": XORGate,
            "XNOR": XNORGate, "INPUT": InputGate, "OUTPUT": OutputGate
        }
        
        gate_class = gate_classes.get(self.selected_gate_type)
        if gate_class:
            self.gate_counter[self.selected_gate_type] += 1
            name = f"{self.selected_gate_type}_{self.gate_counter[self.selected_gate_type]}"
            gate = gate_class(name, x, y)
            self.simulator.add_gate(gate)
            
            # Создать графический элемент
            gate_item = GateItem(gate, self)
            self.scene.addItem(gate_item)
            self.gate_items[gate] = gate_item
            
            self.selected_gate_type = None
            self.view.setCursor(QCursor(Qt.ArrowCursor))
            self.status_label.setText("Готов")
            self.update_connections()
    
    def toggle_connect_mode(self):
        """Переключить режим соединения"""
        self.connecting = not self.connecting
        if self.connecting:
            self.selected_gate_type = None
            self.view.setCursor(QCursor(Qt.PointingHandCursor))
            self.status_label.setText("Режим соединения: кликните на выходной пин, затем на входной")
        else:
            self.view.setCursor(QCursor(Qt.ArrowCursor))
            self.status_label.setText("Готов")
            self.connection_start_gate = None
    
    def run_simulation(self):
        """Запустить симуляцию"""
        self.simulator.simulate()
        self.update_connections()
        # Обновить текст всех вентилей
        for gate, item in self.gate_items.items():
            item.update_text()
        self.status_label.setText("Симуляция завершена")
    
    def clear_canvas(self):
        """Очистить canvas"""
        reply = QMessageBox.question(
            self, "Подтверждение", "Очистить всю схему?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.simulator.clear()
            self.scene.clear()
            self.gate_items.clear()
            self.connection_items.clear()
            self.status_label.setText("Схема очищена")
    
    def show_truth_table(self):
        """Показать таблицу истинности"""
        input_gates = self.simulator.get_input_gates()
        output_gates = self.simulator.get_output_gates()
        
        if not input_gates:
            QMessageBox.information(self, "Информация", 
                                   "Добавьте хотя бы один INPUT вентиль для создания таблицы истинности")
            return
        
        if not output_gates:
            QMessageBox.information(self, "Информация", 
                                   "Добавьте хотя бы один OUTPUT вентиль для создания таблицы истинности")
            return
        
        # Создать диалог с таблицей
        dialog = QDialog(self)
        dialog.setWindowTitle("Таблица истинности")
        dialog.setMinimumSize(600, 400)
        
        layout = QVBoxLayout(dialog)
        
        # Создать таблицу
        num_inputs = len(input_gates)
        num_outputs = len(output_gates)
        num_rows = 2 ** num_inputs
        
        table = QTableWidget(num_rows, num_inputs + num_outputs, dialog)
        
        # Заголовки столбцов
        headers = []
        for i, gate in enumerate(input_gates):
            headers.append(f"Вход {i+1} ({gate.name})")
        for i, gate in enumerate(output_gates):
            headers.append(f"Выход {i+1} ({gate.name})")
        table.setHorizontalHeaderLabels(headers)
        
        # Заполнить таблицу
        for row in range(num_rows):
            # Генерировать комбинацию входов
            input_values = []
            for i in range(num_inputs):
                value = bool((row >> (num_inputs - 1 - i)) & 1)
                input_values.append(value)
                # Установить значение в INPUT вентиль
                input_gates[i].set_value(value)
            
            # Симулировать схему
            self.simulator.simulate()
            
            # Заполнить строку таблицы
            for col in range(num_inputs):
                item = QTableWidgetItem("1" if input_values[col] else "0")
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                table.setItem(row, col, item)
            
            for col in range(num_outputs):
                output_value = output_gates[col].output
                if output_value is None:
                    text = "?"
                else:
                    text = "1" if output_value else "0"
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                # Цветовая индикация
                if output_value is True:
                    item.setBackground(QBrush(QColor(200, 255, 200)))
                elif output_value is False:
                    item.setBackground(QBrush(QColor(255, 200, 200)))
                table.setItem(row, num_inputs + col, item)
        
        # Настройка таблицы
        table.setAlternatingRowColors(True)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        
        layout.addWidget(table)
        
        # Кнопка закрытия
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec_()
        
        # Обновить отображение после закрытия диалога
        self.update_connections()
        for gate, item in self.gate_items.items():
            item.update_text()
    
    def update_connections(self):
        """Обновить отображение соединений"""
        # Удалить старые линии
        for item in self.connection_items:
            self.scene.removeItem(item)
        self.connection_items.clear()
        
        # Нарисовать новые соединения
        for from_gate, to_gate, to_input_index in self.simulator.connections:
            # Координаты выходного пина
            out_x = from_gate.x + from_gate.width
            out_y = from_gate.y + from_gate.height // 2
            
            # Координаты входного пина
            max_inputs = to_gate.get_max_inputs()
            pin_spacing = to_gate.height // (max_inputs + 1)
            in_y = to_gate.y + pin_spacing * (to_input_index + 1)
            in_x = to_gate.x
            
            # Цвет линии зависит от значения
            if from_gate.output is None:
                color = QColor(127, 140, 141)
            elif from_gate.output:
                color = QColor(78, 205, 196)
            else:
                color = QColor(149, 165, 166)
            
            pen = QPen(color, 2)
            
            # Нарисовать линию с изгибом
            mid_x = (out_x + in_x) // 2
            line1 = self.scene.addLine(out_x, out_y, mid_x, out_y, pen)
            line2 = self.scene.addLine(mid_x, out_y, mid_x, in_y, pen)
            line3 = self.scene.addLine(mid_x, in_y, in_x, in_y, pen)
            
            self.connection_items.extend([line1, line2, line3])
        
        # Нарисовать пины на вентилях
        for gate, item in self.gate_items.items():
            # Выходной пин (INPUT тоже имеет выходной пин!)
            out_x = gate.x + gate.width
            out_y = gate.y + gate.height // 2
            if gate.output is None:
                pin_color = QColor(127, 140, 141)
            elif gate.output:
                pin_color = QColor(39, 174, 96)
            else:
                pin_color = QColor(192, 57, 43)
            
            pin = self.scene.addEllipse(out_x - 6, out_y - 6, 12, 12,
                                      QPen(QColor(44, 62, 80), 2),
                                      QBrush(pin_color))
            pin.setZValue(10)  # Поверх других элементов
            self.connection_items.append(pin)
            
            # Входные пины
            if gate.gate_type != "OUTPUT":
                max_inputs = gate.get_max_inputs()
                if max_inputs > 0:
                    pin_spacing = gate.height // (max_inputs + 1)
                    for i in range(max_inputs):
                        in_y = gate.y + pin_spacing * (i + 1)
                        pin = self.scene.addEllipse(gate.x - 6, in_y - 6, 12, 12,
                                                  QPen(QColor(44, 62, 80), 2),
                                                  QBrush(QColor(52, 73, 94)))
                        pin.setZValue(10)
                        self.connection_items.append(pin)
    
    def contextMenuEvent(self, event):
        """Обработка контекстного меню"""
        scene_pos = self.view.mapToScene(self.view.mapFromGlobal(event.globalPos()))
        gate = self.find_gate_at(scene_pos)
        
        if gate and gate.gate_type == "INPUT":
            menu = QMenu(self)
            menu.addAction("Установить 0", lambda: self.set_input_value(gate, False))
            menu.addAction("Установить 1", lambda: self.set_input_value(gate, True))
            menu.addSeparator()
            menu.addAction("Удалить", lambda: self.delete_gate(gate))
            menu.exec_(event.globalPos())
        elif gate:
            menu = QMenu(self)
            menu.addAction("Удалить", lambda: self.delete_gate(gate))
            menu.exec_(event.globalPos())
    
    def set_input_value(self, gate, value):
        """Установить значение входного вентиля"""
        if gate.gate_type == "INPUT":
            gate.set_value(value)
            if gate in self.gate_items:
                self.gate_items[gate].update_text()
    
    def delete_gate(self, gate):
        """Удалить вентиль"""
        self.simulator.remove_gate(gate)
        if gate in self.gate_items:
            self.scene.removeItem(self.gate_items[gate])
            del self.gate_items[gate]
        self.update_connections()
    
    def keyPressEvent(self, event):
        """Обработка нажатий клавиш"""
        if event.key() == Qt.Key_Delete:
            selected_items = self.scene.selectedItems()
            for item in selected_items:
                if isinstance(item, GateItem):
                    self.delete_gate(item.gate)
        super().keyPressEvent(event)
    
    def save_circuit(self):
        """Сохранить схему"""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Сохранить схему", "", "JSON Files (*.json)"
        )
        if filename:
            try:
                data = {
                    "gates": [],
                    "connections": []
                }
                
                gate_ids = {}
                for i, gate in enumerate(self.simulator.gates):
                    gate_id = f"gate_{i}"
                    gate_ids[gate] = gate_id
                    gate_data = {
                        "id": gate_id,
                        "type": gate.gate_type,
                        "name": gate.name,
                        "x": gate.x,
                        "y": gate.y
                    }
                    if gate.gate_type == "INPUT":
                        gate_data["value"] = gate.value
                    data["gates"].append(gate_data)
                
                for from_gate, to_gate, to_input_index in self.simulator.connections:
                    data["connections"].append({
                        "from": gate_ids[from_gate],
                        "to": gate_ids[to_gate],
                        "to_input": to_input_index
                    })
                
                with open(filename, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                
                self.status_label.setText(f"Схема сохранена: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить схему: {e}")
    
    def load_circuit(self):
        """Загрузить схему"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Загрузить схему", "", "JSON Files (*.json)"
        )
        if filename:
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                self.simulator.clear()
                self.scene.clear()
                self.gate_items.clear()
                self.connection_items.clear()
                
                gate_classes = {
                    "AND": ANDGate, "OR": ORGate, "NOT": NOTGate,
                    "NAND": NANDGate, "NOR": NORGate, "XOR": XORGate,
                    "XNOR": XNORGate, "INPUT": InputGate, "OUTPUT": OutputGate
                }
                
                gate_ids = {}
                for gate_data in data["gates"]:
                    gate_class = gate_classes[gate_data["type"]]
                    gate = gate_class(gate_data["name"], gate_data["x"], gate_data["y"])
                    if gate_data["type"] == "INPUT" and "value" in gate_data:
                        gate.set_value(gate_data["value"])
                    self.simulator.add_gate(gate)
                    
                    gate_item = GateItem(gate, self)
                    self.scene.addItem(gate_item)
                    self.gate_items[gate] = gate_item
                    
                    gate_ids[gate_data["id"]] = gate
                
                for conn_data in data["connections"]:
                    from_gate = gate_ids[conn_data["from"]]
                    to_gate = gate_ids[conn_data["to"]]
                    to_input_index = conn_data["to_input"]
                    self.simulator.connect(from_gate, to_gate, to_input_index)
                
                self.update_connections()
                self.status_label.setText(f"Схема загружена: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить схему: {e}")


def main():
    """Главная функция"""
    app = QApplication(sys.argv)
    window = LogicGateSimulator()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
