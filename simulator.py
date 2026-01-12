"""
Движок симуляции логических схем
"""


class Simulator:
    """Класс для симуляции логических схем"""
    
    def __init__(self):
        self.gates = []
        self.connections = []  # Список соединений (from_gate, to_gate, to_input_index)
    
    def add_gate(self, gate):
        """Добавить вентиль в схему"""
        if gate not in self.gates:
            self.gates.append(gate)
    
    def remove_gate(self, gate):
        """Удалить вентиль из схемы"""
        if gate in self.gates:
            # Удалить все соединения с этим вентилем
            self.connections = [
                conn for conn in self.connections
                if conn[0] != gate and conn[1] != gate
            ]
            # Удалить вентиль из входов других вентилей
            for g in self.gates:
                g.remove_input(gate)
            self.gates.remove(gate)
    
    def connect(self, from_gate, to_gate, to_input_index=0):
        """Соединить два вентиля"""
        # Проверить, не превышает ли количество входов
        if to_input_index >= to_gate.get_max_inputs():
            return False
        
        # Удалить старое соединение на этот вход, если есть
        self.disconnect_input(to_gate, to_input_index)
        
        # Добавить новое соединение
        connection = (from_gate, to_gate, to_input_index)
        if connection not in self.connections:
            self.connections.append(connection)
            to_gate.add_input(from_gate)
            return True
        return False
    
    def disconnect_input(self, gate, input_index):
        """Отсоединить вход вентиля"""
        connections_to_remove = [
            conn for conn in self.connections
            if conn[1] == gate and conn[2] == input_index
        ]
        for conn in connections_to_remove:
            self.connections.remove(conn)
            gate.remove_input(conn[0])
    
    def disconnect(self, from_gate, to_gate):
        """Отсоединить два вентиля"""
        connections_to_remove = [
            conn for conn in self.connections
            if conn[0] == from_gate and conn[1] == to_gate
        ]
        for conn in connections_to_remove:
            self.connections.remove(conn)
            to_gate.remove_input(from_gate)
    
    def simulate(self):
        """Выполнить симуляцию схемы"""
        # Сначала обновить все входные вентили
        input_gates = [g for g in self.gates if g.gate_type == "INPUT"]
        for gate in input_gates:
            gate.compute()
        
        # Топологическая сортировка для правильного порядка вычислений
        sorted_gates = self._topological_sort()
        
        # Вычислить выходы всех вентилей
        for gate in sorted_gates:
            if gate.gate_type != "INPUT":
                gate.output = gate.compute()
    
    def _topological_sort(self):
        """Топологическая сортировка вентилей для правильного порядка вычислений"""
        # Создать граф зависимостей
        in_degree = {gate: 0 for gate in self.gates}
        graph = {gate: [] for gate in self.gates}
        
        for from_gate, to_gate, _ in self.connections:
            graph[from_gate].append(to_gate)
            in_degree[to_gate] += 1
        
        # Алгоритм Кана (Kahn's algorithm)
        queue = [gate for gate in self.gates if in_degree[gate] == 0]
        result = []
        
        while queue:
            gate = queue.pop(0)
            result.append(gate)
            
            for neighbor in graph[gate]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return result
    
    def get_output_gates(self):
        """Получить все выходные вентили"""
        return [g for g in self.gates if g.gate_type == "OUTPUT"]
    
    def get_input_gates(self):
        """Получить все входные вентили"""
        return [g for g in self.gates if g.gate_type == "INPUT"]
    
    def clear(self):
        """Очистить схему"""
        self.gates.clear()
        self.connections.clear()

