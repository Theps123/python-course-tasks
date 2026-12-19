import json

# Базовый класс записи студента
class StudentRecord:
    def __init__(self, student_uuid, student, start_date):
        self.__student_uuid = student_uuid
        self.student = student
        self.start_date = start_date

    def get_student_uuid(self):
        return self.__student_uuid

    def __str__(self):
        return (
            f"Запись {self.__student_uuid} "
            f"({self.student}, {self.start_date})"
        )

    def __eq__(self, other):
        if not isinstance(other, StudentRecord):
            return False
        return self.__student_uuid == other.get_student_uuid()


# Запись о прохождении курса
class Enrollment(StudentRecord):
    def __init__(self, student_uuid, student, course, start_date, progress):
        super().__init__(student_uuid, student, start_date)
        self.course = course
        self.progress = progress

    def is_passed(self):
        return self.progress >= 85

    def __str__(self):
        return f"{super().__str__()} — {self.course} ({self.progress}%)"


# Чтение данных из JSON
def load_data(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Ошибка: файл {filename} не найден")
        return []
    except json.JSONDecodeError:
        print(f"Ошибка: некорректный JSON в файле {filename}")
        return []


# Создание объектов из словарей
def create_enrollments(raw_data):
    enrollments = []
    for row in raw_data:
        try:
            item = Enrollment(
                row["student_course_uuid"],
                row["student"],
                row["course"],
                row["start_date"],
                row["progress"],
            )
            enrollments.append(item)
        except KeyError as missing_key:
            print(f"Пропущена запись, нет ключа: {missing_key}")
    return enrollments


def add_to_dict(totals, key, amount=1):
    totals[key] = totals.get(key, 0) + amount


# Поиск всех лидеров по максимальному значению с учетом ничьей
def find_leaders(totals):
    if not totals:
        return {}

    best_value = None
    for value in totals.values():
        if best_value is None or value > best_value:
            best_value = value

    leaders = {}
    for name, value in totals.items():
        if value == best_value:
            leaders[name] = round(value, 2)
    return leaders


# Основной анализ записей
def analyze_enrollments(enrollments):
    students_per_course = {}
    passed_per_course = {}
    courses_per_student = {}

    for item in enrollments:
        add_to_dict(students_per_course, item.course)
        add_to_dict(courses_per_student, item.student)

        # Курс считается пройденным при прогрессе от 85%
        if item.is_passed():
            add_to_dict(passed_per_course, item.course)

    if students_per_course:
        total_students = sum(students_per_course.values())
        average_students = round(
            total_students / len(students_per_course), 2
        )
    else:
        average_students = None

    completion_rates = {}
    for course, total_count in students_per_course.items():
        passed_count = passed_per_course.get(course, 0)
        completion_rates[course] = (passed_count / total_count) * 100

    return {
        "students_per_course": students_per_course,
        "average_students": average_students,
        "best_completion_percent": find_leaders(completion_rates),
        "most_courses": find_leaders(courses_per_student),
    }


# Сохранение результата в JSON
def save_result(filename, result):
    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=2)
        return True
    except PermissionError:
        print(f"Ошибка: нет прав для записи файла {filename}")

def main():
    raw_data = load_data("V_2_data.json")
    if not raw_data:
        return

    enrollments = create_enrollments(raw_data)
    if not enrollments:
        return

    result = analyze_enrollments(enrollments)
    save_result("result.json", result)
    print("Готово! Результат сохранен в result.json")


if __name__ == "__main__":
    main()