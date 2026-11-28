from .persona import ValidacionError

class StockInsuficiente(Exception): pass

class Medicamento:
    def __init__(self, codigo: str, nombre: str, stock: int, minimo: int = 5):
        if not codigo or not nombre:
            raise ValidacionError("Código y nombre del medicamento son obligatorios.")
        if not isinstance(stock, int) or isinstance(stock, bool) or stock < 0 or minimo < 0:
            raise ValidacionError("Stock y mínimo deben ser enteros no negativos.")
        self.codigo, self.nombre, self.stock, self.minimo = codigo, nombre, stock, minimo

    def to_dict(self) -> dict:
        return {"codigo": self.codigo, "nombre": self.nombre, "stock": self.stock, "minimo": self.minimo}

class Inventario:
    def __init__(self):
        self._items: dict[str, Medicamento] = {}

    def registrar(self, med: Medicamento) -> None:
        if med.codigo in self._items:
            raise ValidacionError("El medicamento ya está registrado.")
        self._items[med.codigo] = med

    def _get(self, codigo: str) -> Medicamento:
        if codigo not in self._items:
            raise ValidacionError(f"Medicamento inexistente: {codigo}")
        return self._items[codigo]

    def agregar_stock(self, codigo: str, cantidad: int) -> int:
        if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad <= 0:
            raise ValidacionError("La cantidad debe ser un entero positivo.")
        m = self._get(codigo); m.stock += cantidad
        return m.stock

    def verificar(self, pedido: dict) -> None:
        for cod, cant in pedido.items():
            if not isinstance(cant, int) or isinstance(cant, bool) or cant <= 0:
                raise ValidacionError("La cantidad debe ser un entero positivo.")
            if self._get(cod).stock < cant:
                raise StockInsuficiente(f"Stock insuficiente de {self._items[cod].nombre}.")

    def dispensar(self, pedido: dict) -> None:
        """Atómico: valida todo el pedido antes de descontar cualquier unidad."""
        self.verificar(pedido)
        for cod, cant in pedido.items():
            self._items[cod].stock -= cant

    def stock_bajo(self) -> list[Medicamento]:
        return [m for m in self._items.values() if m.stock <= m.minimo]

    def todos(self) -> list[Medicamento]:
        return list(self._items.values())
