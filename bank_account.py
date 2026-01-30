class InsufficientFundsError(Exception):
    """Исключение, которое возникает при недостатке средств на счете."""
    pass


class BankAccount:
    """Класс для управления банковским счетом."""

    def __init__(self, initial_balance: float = 0.0) -> None:
        """
        Инициализирует банковский счет с начальным балансом.

        Args:
            initial_balance (float): Начальный баланс счета. По умолчанию 0.0.
        """
        self._balance = initial_balance

    def deposit(self, amount: float) -> None:
        """
        Пополняет счет на указанную сумму.

        Args:
            amount (float): Сумма для пополнения счета.
        """
        if amount < 0:
            raise ValueError("Сумма пополнения должна быть неотрицательной.")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        """
        Снимает с счета указанную сумму.

        Args:
            amount (float): Сумма для снятия с счета.

        Raises:
            InsufficientFundsError: Если на счете недостаточно средств.
        """
        if amount < 0:
            raise ValueError("Сумма снятия должна быть неотрицательной.")
        if amount > self._balance:
            raise InsufficientFundsError("На счете недостаточно средств.")
        self._balance -= amount

    def get_balance(self) -> float:
        """
        Возвращает текущий баланс счета.

        Returns:
            float: Текущий баланс счета.
        """
        return self._balance


def main() -> None:
    """Пример использования класса BankAccount."""
    account = BankAccount(1000.0)
    print(f"Начальный баланс: {account.get_balance()}")

    account.deposit(500.0)
    print(f"Баланс после пополнения: {account.get_balance()}")

    account.withdraw(200.0)
    print(f"Баланс после снятия: {account.get_balance()}")

    try:
        account.withdraw(2000.0)
    except InsufficientFundsError as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()