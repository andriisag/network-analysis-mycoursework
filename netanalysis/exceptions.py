# Класи винятків для операцій з мережею та файлами.


# Базовий виняток для помилок при роботі з мережею.
class NetworkError(Exception):
    pass


# Некоректні дані вузла (наприклад, порожній ідентифікатор).
class InvalidNodeError(NetworkError):
    pass


# Вузол із вказаним ідентифікатором відсутній у графі.
class NodeNotFoundError(NetworkError):

    def __init__(self, node_id):
        super().__init__(f"Вузол '{node_id}' не знайдено в мережі")
        self.node_id = node_id


# Спроба додати вузол із вже існуючим ідентифікатором.
class DuplicateNodeError(NetworkError):

    def __init__(self, node_id):
        super().__init__(f"Вузол '{node_id}' уже існує в мережі")
        self.node_id = node_id


# Некоректні параметри зв'язку (петля, недопустима вага або відсутнє ребро).
class InvalidConnectionError(NetworkError):
    pass


# Зв'язок між вказаною парою вузлів уже існує.
class DuplicateConnectionError(InvalidConnectionError):
    pass


# Маршрут між початковим і цільовим вузлами відсутній.
class NoPathError(NetworkError):

    def __init__(self, source, target):
        super().__init__(f"Шляху від '{source}' до '{target}' не існує")
        self.source = source
        self.target = target


# Некоректні вхідні параметри генератора, бенчмарку або фабрики.
class InvalidParameterError(NetworkError):
    pass


# Помилка читання або запису файлу мережі.
class NetworkFileError(NetworkError):
    pass


# Вміст файлу не відповідає очікуваній структурі JSON.
class DataFormatError(NetworkFileError):
    pass
