from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone

from . import __name__ as module_name

from NiNo.models import Group, Subject, TeacherProfile, StaffContact, Lesson, Homework

import datetime


class Command(BaseCommand):
    help = 'Seed database with demo data for NiNo app'

    def handle(self, *args, **options):
        self.stdout.write('Seeding demo data...')

        # Users and TeacherProfiles
        user_data = [
            ('alice', 'alice@example.com', 'Alice Teacher'),
            ('bob', 'bob@example.com', 'Bob Lecturer'),
        ]
        teachers = []
        for username, email, full_name in user_data:
            user, created = User.objects.get_or_create(username=username, defaults={'email': email})
            if created:
                user.set_password('password')
                user.save()
            tp, _ = TeacherProfile.objects.get_or_create(user=user, defaults={
                'full_name': full_name,
                'department': 'Институт информатики',
                'position': 'Преподаватель',
                'work_email': email,
            })
            teachers.append(tp)

        # Groups
        group_names = ['ИВТ-21-1', 'ПИ-20-2']
        groups = []
        for name in group_names:
            g, _ = Group.objects.get_or_create(name=name)
            groups.append(g)

        # Subjects
        subj_list = [
            ('Инженерная графика', 'IG-101'),
            ('Дизайн мышление', 'DM-202'),
            ('Аналитика данных', 'AD-303'),
        ]
        subjects = []
        for name, code in subj_list:
            s, _ = Subject.objects.get_or_create(name=name, code=code)
            subjects.append(s)

        # Staff contacts
        staff_list = [
            ('Елена Смирнова', 'Зав. кафедры', 'Кафедра ИТ', 'elena.smirnova@example.com'),
            ('Иван Петров', 'Методист', 'Учебный отдел', 'ivan.petrov@example.com'),
        ]
        for full_name, position, department, email in staff_list:
            StaffContact.objects.get_or_create(
                full_name=full_name,
                position=position,
                department=department,
                work_email=email,
            )

        # Lessons (next 3 days sample)
        today = datetime.date.today()
        for i in range(3):
            lesson_date = today + datetime.timedelta(days=i)
            Lesson.objects.get_or_create(
                date=lesson_date,
                start_time=datetime.time(9 + i, 0),
                end_time=datetime.time(10 + i, 30),
                group=groups[i % len(groups)],
                subject=subjects[i % len(subjects)],
                teacher=teachers[i % len(teachers)],
                classroom=f"Аудитория {100 + i}",
                lesson_type='Лекция',
            )

        # Homework
        Homework.objects.get_or_create(
            subject=subjects[0],
            group=groups[0],
            teacher=teachers[0],
            title='Домашнее: Основы черчения',
            description='Подготовить эскиз детали и выполнить чертёж по образцу.',
            due_date=today + datetime.timedelta(days=7),
        )

        Homework.objects.get_or_create(
            subject=subjects[1],
            group=groups[1],
            teacher=teachers[1],
            title='Домашнее: Дизайн-мини проект',
            description='Сделайте прототип интерфейса в Figma и загрузите ссылку.',
            due_date=today + datetime.timedelta(days=5),
        )

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
