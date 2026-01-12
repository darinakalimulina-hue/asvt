"""
Классы логических вентилей для симулятора
"""


class LogicGate:
    """Базовый класс для логических вентилей"""
    
    def __init__(self, name, gate_type, x=0, y=0):
        self.name = name
        self.gate_type = gate_type
        self.x = x
        self.y = y
        self.inputs = []
        self.output = None
        self.input_pins = []
        self.output_pin = None
        self.width = 80
        self.height = 60
        
    def add_input(self, gate):
        """Добавить вход от другого вентиля"""
        if len(self.inputs) < self.get_max_inputs():
            self.inputs.append(gate)
            return True
        return False
    
    def remove_input(self, gate):
        """Удалить вход"""
        if gate in self.inputs:
            self.inputs.remove(gate)
            return True
        return False
    
    def get_max_inputs(self):
        """Максимальное количество входов"""
        if self.gate_type == "NOT":
            return 1
        return 2
    
    def compute(self):
        """Вычислить выход вентиля"""
        if len(self.inputs) < self.get_max_inputs():
            return None
        
        values = [inp.output if inp.output is not None else None for inp in self.inputs]
        if None in values:
            return None
        
        return self._compute_logic(values)
    
    def _compute_logic(self, inputs):
        """Вычислить логическую функцию (переопределяется в подклассах)"""
        raise NotImplementedError
    
    def get_label(self):
        """Получить метку для отображения"""
        return self.gate_type


class ANDGate(LogicGate):
    """Вентиль AND"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "AND", x, y)
    
    def _compute_logic(self, inputs):
        return inputs[0] and inputs[1]


class ORGate(LogicGate):
    """Вентиль OR"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "OR", x, y)
    
    def _compute_logic(self, inputs):
        return inputs[0] or inputs[1]


class NOTGate(LogicGate):
    """Вентиль NOT"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "NOT", x, y)
        self.width = 60
    
    def _compute_logic(self, inputs):
        return not inputs[0]


class NANDGate(LogicGate):
    """Вентиль NAND"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "NAND", x, y)
    
    def _compute_logic(self, inputs):
        return not (inputs[0] and inputs[1])


class NORGate(LogicGate):
    """Вентиль NOR"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "NOR", x, y)
    
    def _compute_logic(self, inputs):
        return not (inputs[0] or inputs[1])


class XORGate(LogicGate):
    """Вентиль XOR"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "XOR", x, y)
    
    def _compute_logic(self, inputs):
        return inputs[0] != inputs[1]


class XNORGate(LogicGate):
    """Вентиль XNOR"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "XNOR", x, y)
    
    def _compute_logic(self, inputs):
        return inputs[0] == inputs[1]


class InputGate(LogicGate):
    """Входной вентиль (источник сигнала)"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "INPUT", x, y)
        self.value = False
        self.output = False
        self.width = 60
        self.height = 40
    
    def get_max_inputs(self):
        return 0
    
    def _compute_logic(self, inputs):
        return self.value
    
    def set_value(self, value):
        """Установить значение входа"""
        self.value = value
        self.output = value
    
    def compute(self):
        """Вычислить выход (всегда возвращает установленное значение)"""
        return self.output


class OutputGate(LogicGate):
    """Выходной вентиль (индикатор)"""
    
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "OUTPUT", x, y)
        self.width = 60
        self.height = 40
    
    def get_max_inputs(self):
        return 1
    
    def _compute_logic(self, inputs):
        return inputs[0] if inputs else None
    
    def compute(self):
        """Вычислить выход"""
        if len(self.inputs) == 0:
            return None
        if self.inputs[0].output is None:
            return None
        return self.inputs[0].output

