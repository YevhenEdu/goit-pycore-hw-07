from datetime import datetime, timedelta
from collections import UserDict


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not self.validate(value):
            raise ValueError("Телефонний номер повинен складатися з 10 цифр.")
        super().__init__(value)

    @staticmethod
    def validate(value):
        return value.isdigit() and len(value) == 10


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Невірний формат дати. Використовуйте DD.MM.YYYY")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        phone_to_remove = self.find_phone(phone)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
        else:
            raise ValueError(f"Телефон {phone} не знайдено.")

    def edit_phone(self, old_phone, new_phone):
        phone_to_edit = self.find_phone(old_phone)
        if phone_to_edit:
            self.add_phone(new_phone)
            self.remove_phone(old_phone)
        else:
            raise ValueError(f"Телефон {old_phone} не знайдено.")

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones_str = '; '.join(p.value for p in self.phones)
        birthday_str = f", день народження: {self.birthday}" if self.birthday else ""
        return f"Контакт: {self.name.value}, телефони: {phones_str}{birthday_str}"


class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name: str):
        return self.data.get(name)

    def delete(self, name: str):
        if name in self.data:
            del self.data[name]
        else:
            raise KeyError(f"Контакт {name} не знайдено.")

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming_birthdays = []

        for record in self.data.values():
            if record.birthday:
                birthday_this_year = record.birthday.value.replace(year=today.year)

                if birthday_this_year < today:
                    birthday_this_year = record.birthday.value.replace(year=today.year + 1)

                days_until_birthday = (birthday_this_year - today).days

                if 0 <= days_until_birthday <= 7:
                    # Якщо день народження випадає на вихідні, переносимо на понеділок
                    congratulation_date = birthday_this_year
                    if birthday_this_year.weekday() == 5:  # Субота
                        congratulation_date = birthday_this_year + timedelta(days=2)
                    elif birthday_this_year.weekday() == 6:  # Неділя
                        congratulation_date = birthday_this_year + timedelta(days=1)

                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                    })

        return upcoming_birthdays


# Обробка помилок
def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Помилка вводу: {e}"
        except KeyError as e:
            return f"Помилка ключа: {e}"
        except IndexError:
            return "Помилка: недостатньо аргументів."
        except Exception as e:
            return f"Виникла помилка: {e}"

    return inner


def parse_input(user_input):
    parts = user_input.strip().split()
    command = parts[0].lower() if parts else ""
    args = parts[1:]
    return command, args


# Обробники команд
@input_error
def add_contact(args, book: AddressBook):
    if len(args) < 2:
        return "Помилка: потрібно вказати ім'я та телефон."

    name, phone, *_ = args
    record = book.find(name)
    message = "Контакт оновлено."

    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Контакт додано."

    if phone:
        record.add_phone(phone)

    return message


@input_error
def change_contact(args, book: AddressBook):
    if len(args) < 3:
        return "Помилка: потрібно вказати ім'я, старий телефон та новий телефон."

    name, old_phone, new_phone, *_ = args
    record = book.find(name)

    if record is None:
        return f"Контакт {name} не знайдено."

    record.edit_phone(old_phone, new_phone)
    return "Телефон змінено."


@input_error
def show_phone(args, book: AddressBook):
    if len(args) < 1:
        return "Помилка: потрібно вказати ім'я."

    name = args[0]
    record = book.find(name)

    if record is None:
        return f"Контакт {name} не знайдено."

    return str(record)


@input_error
def show_all(book: AddressBook):
    if not book.data:
        return "Адресна книга порожня."

    result = []
    for record in book.data.values():
        result.append(str(record))

    return "\n".join(result)


@input_error
def add_birthday(args, book: AddressBook):
    if len(args) < 2:
        return "Помилка: потрібно вказати ім'я та дату народження (DD.MM.YYYY)."

    name, birthday, *_ = args
    record = book.find(name)

    if record is None:
        return f"Контакт {name} не знайдено."

    record.add_birthday(birthday)
    return "День народження додано."


@input_error
def show_birthday(args, book: AddressBook):
    if len(args) < 1:
        return "Помилка: потрібно вказати ім'я."

    name = args[0]
    record = book.find(name)

    if record is None:
        return f"Контакт {name} не знайдено."

    if record.birthday is None:
        return f"У контакту {name} не вказано день народження."

    return f"День народження {name}: {record.birthday}"


@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()

    if not upcoming:
        return "Немає днів народження на наступному тижні."

    result = ["Дні народження на наступному тижні:"]
    for item in upcoming:
        result.append(f"{item['name']}: {item['congratulation_date']}")

    return "\n".join(result)


# Головна функція
def main():
    book = AddressBook()
    print("Ласкаво просимо до бота-асистента!")

    while True:
        user_input = input("Введіть команду: ")
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("До побачення!")
            break

        elif command == "hello":
            print("Як я можу вам допомогти?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Невірна команда.")


if __name__ == "__main__":
    main()
