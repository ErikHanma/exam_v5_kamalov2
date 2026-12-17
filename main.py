import json
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
from operator import itemgetter


# предварительно названия функций:
# 1) counts_appointments; 2) best_doctr; 3) rich_patient; 4) suckers

# абсолютный путь к папке исполняемого файла где мы запускаем нашу программу
BASE_DIR = Path(__file__).resolve().parent

# выгрузка json данных для обработки
def load_data(filename):
    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)
    return data


# запись файла в result.json
def save_result(filename, result):
    with open(filename, "w", encoding="utf-8") as file:
        # ensure_ascii смотрит на кириллицу насколько я помню; indent делает отсупы в json файле созданном
        json.dump(result, file, ensure_ascii=False, indent=4)


# №1
def counts_appointments(appointments):
    # counter автоматически подсчитывает уникальные элементы и создаёт словарь
    return Counter(item.status for item in appointments)


# №2
def best_doctr(appointments):
    totals = defaultdict(int)

    # заполняем уже созданный "дефолтный" список и с помощью магии заполняем его
    for item in appointments:
        if item.is_completed():
            totals[item.doctor_name] += item.cost

    # извлекаем все элементы и по второму полю смотри значения и функция max выбирает среди них наибольший и возвращает нужный ключ и значение
    best = max(totals.items(), key=itemgetter(1), default=None)

    if best is None:
        return None

    name, total = best

    return {"doctor_name": name, "total": total}


# №3
def rich_patient(appointments):
    totals = defaultdict(int)

    # заполняем уже созданный "дефолтный" список и с помощью магии заполняем его
    for item in appointments:
        if item.is_completed():
            totals[item.patient_name] += item.cost

    # извлекаем все элементы и по второму полю смотри значения и функция max выбирает среди них наибольший и возвращает нужный ключ и значение
    best = max(totals.items(), key=itemgetter(1), default=None)

    if best is None:
        return None

    name, total_cost = best

    return {"patient_name": name, "total_cost": total_cost}


# №4
def suckers(appointments):
    department_costs = defaultdict(list)

    # заполняем уже созданный "дефолтный" список и с помощью магии заполняем его (только уже добавляем к нашему ключу значения списка) ("": [])
    for item in appointments:
        if item.is_completed():
            department_costs[item.department].append(item.cost)

    # извлекаем среднее значение через mean - берёт подходящий ("": []) смотрит на количество элементов в [] и потом смотрит среднее
    averages = {
        department: mean(values)
        for department, values in department_costs.items()
    }

    worst = min(averages.items(), key=itemgetter(1), default=None)

    if worst is None:
        return None

    department, average = worst

    return {"department_name": department, "averages_cost": round(average, 2)}


# общий (пожалуй единственный который нужен вообще) класс объекта Appoint (Встреча с пациентом)
class Appointment():
    # конструктор
    def __init__(self, item):
        self.__appointment_id = item["appointment_id"]
        self.patient_name = item["patient_name"]
        self.doctor_name = item["doctor_name"]
        self.department = item["department"]
        self.status = item["status"]
        self.cost = item["cost"]

    # извлекаем приватный атррибут
    def get_appointment_id(self):
        return self.__appointment_id

    # по критериям надо
    def __str__(self):
        return f"{self.__appointment_id}: Appointment"

    # по критериям надо
    def __eq__(self, other):
        if not isinstance(other, Appointment):
            return NotImplemented

        return self.get_appointment_id() == other.get_appointment_id()

    # удобно проверить сразу завершился ли приём или нет: True or False
    def is_completed(self):
        return self.status == "Completed"


# главный исполняемый файл (вернее где запускаются все функции и выводится результат)
def main():
    try:
        data_path = BASE_DIR / "data.json"
        result_path = BASE_DIR / "result.json"

        data = load_data(data_path)

        appointments = [Appointment(item) for item in data]

        # все результаты в один большой словарь
        result = {
            "task1": counts_appointments(appointments),
            "task2": best_doctr(appointments),
            "task3": rich_patient(appointments),
            "task4": suckers(appointments)
        }

        save_result(result_path, result)

        # print(counts_appointments(appointments))
        # print(best_doctr(appointments))
        # print(rich_patient(appointments))
        # print(suckers(appointments))
    
    except FileNotFoundError as error:
        print(f"Файл не найден: {error.filename}")

    except json.JSONDecodeError as error:
        print(f"Ошибка в json файле: {error}")


# не доконца сам понял но выглядит прикольно: тип смотрит если name=main то мы сразу запускаем главную функцию main
if __name__ == "__main__":
    main()