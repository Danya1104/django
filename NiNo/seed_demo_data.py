from datetime import date, time, timedelta

from django.contrib.auth import get_user_model

from NiNo.models import Group, Homework, Lesson, StaffContact, Subject, TeacherProfile


def run():
  """
  Заполнение базы демонстрационными данными:
  - создаёт пользователя root (если ещё нет)
  - создаёт профиль преподавателя
  - добавляет группы, предметы, сотрудников, пары и домашние задания

  Скрипт можно запускать повторно — используется get_or_create.
  """

  User = get_user_model()

  root, _ = User.objects.get_or_create(
      username="root", defaults={"email": "root@example.com", "is_staff": True, "is_superuser": True}
  )
  root.is_staff = True
  root.is_superuser = True
  root.set_password("root")
  root.save()

  tp, _ = TeacherProfile.objects.get_or_create(
      user=root,
      defaults={
          "full_name": "Администратор системы",
          "department": "ИТ",
          "position": "Старший преподаватель",
          "work_email": "root@example.com",
      },
  )

  g1, _ = Group.objects.get_or_create(name="ИВТ-21-1")
  g2, _ = Group.objects.get_or_create(name="ИВТ-21-2")

  math, _ = Subject.objects.get_or_create(name="Математический анализ", defaults={"code": "MATH-101"})
  prog, _ = Subject.objects.get_or_create(
      name="Программирование на Python", defaults={"code": "PY-201"}
  )

  StaffContact.objects.get_or_create(
      full_name="Иванов Иван Иванович",
      position="Доцент",
      department="Кафедра информатики",
      work_email="ivanov@example.com",
  )
  StaffContact.objects.get_or_create(
      full_name="Петров Пётр Петрович",
      position="Старший преподаватель",
      department="Кафедра математики",
      work_email="petrov@example.com",
  )

  today = date.today()

  Lesson.objects.get_or_create(
      date=today,
      start_time=time(9, 0),
      end_time=time(10, 30),
      group=g1,
      subject=math,
      teacher=tp,
      defaults={
          "classroom": "А-101",
          "lesson_type": "Лекция",
      },
  )

  Lesson.objects.get_or_create(
      date=today,
      start_time=time(11, 0),
      end_time=time(12, 30),
      group=g2,
      subject=prog,
      teacher=tp,
      defaults={
          "classroom": "Б-202",
          "lesson_type": "Практика",
      },
  )

  Homework.objects.get_or_create(
      subject=prog,
      group=g1,
      teacher=tp,
      title="Циклы и функции",
      defaults={
          "description": "Реализовать 5 задач на циклы и написать по одной функции к каждой задаче.",
          "due_date": today + timedelta(days=7),
      },
  )

  Homework.objects.get_or_create(
      subject=math,
      group=g2,
      teacher=tp,
      title="Производные",
      defaults={
          "description": "Решить 10 задач на нахождение производных.",
          "due_date": today + timedelta(days=5),
      },
  )

  print("Demo data loaded")


