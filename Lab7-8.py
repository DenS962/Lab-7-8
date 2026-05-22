
# =========================================================
# ЗАВДАННЯ 1
# ПРОЄКТУВАННЯ ТА РЕАЛІЗАЦІЯ МОДЕЛЕЙ DJANGO
# =========================================================

from django.db import models
from django.contrib.auth.models import User


# ---------------------------------------------------------
# Модель профілю користувача
# OneToOneField = один-до-одного
# ---------------------------------------------------------
class Profile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    phone = models.CharField(
        max_length=20,
        unique=True
    )

    city = models.CharField(
        max_length=100
    )

    birth_date = models.DateField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["user"]
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

    def __str__(self):
        return f"{self.user.username} profile"


# ---------------------------------------------------------
# Модель категорії книг
# ---------------------------------------------------------
class Category(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


# ---------------------------------------------------------
# Модель автора
# ---------------------------------------------------------
class Author(models.Model):

    first_name = models.CharField(
        max_length=100
    )

    last_name = models.CharField(
        max_length=100
    )

    email = models.EmailField(
        unique=True
    )

    class Meta:
        ordering = ["last_name"]
        verbose_name = "Author"
        verbose_name_plural = "Authors"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# ---------------------------------------------------------
# Модель книги
# ManyToManyField = багато-до-багатьох
# ForeignKey = один-до-багатьох
# ---------------------------------------------------------
class Book(models.Model):

    STATUS_CHOICES = [
        ("available", "Available"),
        ("borrowed", "Borrowed"),
    ]

    title = models.CharField(
        max_length=255
    )

    description = models.TextField()

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE
    )

    authors = models.ManyToManyField(
        Author
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["title"]
        verbose_name = "Book"
        verbose_name_plural = "Books"

    def __str__(self):
        return self.title


# =========================================================
# ЗАВДАННЯ 2
# МІГРАЦІЇ DJANGO
# =========================================================

"""
Команди для міграцій:

python manage.py makemigrations
python manage.py migrate

Після зміни моделей:

python manage.py makemigrations
python manage.py migrate

Перегляд міграцій:

python manage.py showmigrations

Перегляд SQL:

python manage.py sqlmigrate app_name 0001
"""


# =========================================================
# ЗАВДАННЯ 3
# FLASK-SQLALCHEMY + FLASK-MIGRATE
# =========================================================

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)

# SQLite база даних
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///library.db"

db = SQLAlchemy(app)
migrate = Migrate(app, db)


# ---------------------------------------------------------
# Проміжна таблиця many-to-many
# ---------------------------------------------------------
book_author = db.Table(
    "book_author",

    db.Column(
        "book_id",
        db.Integer,
        db.ForeignKey("book.id")
    ),

    db.Column(
        "author_id",
        db.Integer,
        db.ForeignKey("author.id")
    )
)


# ---------------------------------------------------------
# Flask Category
# ---------------------------------------------------------
class FlaskCategory(db.Model):

    __tablename__ = "category"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        unique=True
    )

    description = db.Column(
        db.Text
    )

    books = db.relationship(
        "FlaskBook",
        backref="category",
        lazy=True
    )

    def __repr__(self):
        return self.name


# ---------------------------------------------------------
# Flask Author
# ---------------------------------------------------------
class FlaskAuthor(db.Model):

    __tablename__ = "author"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    first_name = db.Column(
        db.String(100)
    )

    last_name = db.Column(
        db.String(100)
    )

    email = db.Column(
        db.String(120),
        unique=True
    )

    def __repr__(self):
        return f"{self.first_name} {self.last_name}"


# ---------------------------------------------------------
# Flask Book
# ---------------------------------------------------------
class FlaskBook(db.Model):

    __tablename__ = "book"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(255)
    )

    description = db.Column(
        db.Text
    )

    price = db.Column(
        db.Float
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("category.id")
    )

    authors = db.relationship(
        "FlaskAuthor",
        secondary=book_author,
        backref="books"
    )

    def __repr__(self):
        return self.title


"""
Flask migration commands:

flask db init
flask db migrate -m "Initial migration"
flask db upgrade
"""


# =========================================================
# ЗАВДАННЯ 4
# ORM CRUD ОПЕРАЦІЇ
# =========================================================

from django.db.models import Avg, Count, Q


# ---------------------------------------------------------
# CREATE
# ---------------------------------------------------------
category = Category.objects.create(
    name="Programming",
    description="Programming books"
)

author = Author.objects.create(
    first_name="John",
    last_name="Smith",
    email="john@example.com"
)

book = Book.objects.create(
    title="Python Basics",
    description="Learn Python",
    price=500,
    category=category
)

book.authors.add(author)


# ---------------------------------------------------------
# READ
# ---------------------------------------------------------
all_books = Book.objects.all()


# ---------------------------------------------------------
# UPDATE
# ---------------------------------------------------------
book.price = 600
book.save()


# ---------------------------------------------------------
# DELETE
# ---------------------------------------------------------
# book.delete()


# ---------------------------------------------------------
# FILTER
# ---------------------------------------------------------
cheap_books = Book.objects.filter(
    price__lt=700
)


# ---------------------------------------------------------
# EXCLUDE
# ---------------------------------------------------------
not_available = Book.objects.exclude(
    status="available"
)


# ---------------------------------------------------------
# Q OBJECTS
# ---------------------------------------------------------
complex_query = Book.objects.filter(
    Q(price__lt=700) | Q(status="borrowed")
)


# ---------------------------------------------------------
# AGGREGATE
# ---------------------------------------------------------
average_price = Book.objects.aggregate(
    Avg("price")
)


# ---------------------------------------------------------
# ANNOTATE
# ---------------------------------------------------------
categories = Category.objects.annotate(
    books_count=Count("book")
)


# ---------------------------------------------------------
# SELECT RELATED
# ---------------------------------------------------------
books_with_category = Book.objects.select_related(
    "category"
)


# ---------------------------------------------------------
# PREFETCH RELATED
# ---------------------------------------------------------
books_with_authors = Book.objects.prefetch_related(
    "authors"
)


# =========================================================
# FLASK CRUD
# =========================================================

with app.app_context():

    # CREATE
    flask_category = FlaskCategory(
        name="Databases",
        description="DB books"
    )

    db.session.add(flask_category)
    db.session.commit()

    # READ
    books = FlaskBook.query.all()

    # UPDATE
    flask_category.name = "Updated category"
    db.session.commit()

    # DELETE
    # db.session.delete(flask_category)
    # db.session.commit()


# ---------------------------------------------------------
# TRANSACTION EXAMPLE
# ---------------------------------------------------------
try:

    with app.app_context():

        new_author = FlaskAuthor(
            first_name="Anna",
            last_name="Brown",
            email="anna@example.com"
        )

        db.session.add(new_author)

        # Симуляція помилки
        raise Exception("Transaction error")

        db.session.commit()

except Exception:

    db.session.rollback()


# =========================================================
# ЗАВДАННЯ 5
# PYTEST TESTS
# =========================================================

import pytest


# ---------------------------------------------------------
# FIXTURE
# ---------------------------------------------------------
@pytest.fixture
def category_fixture():

    return Category.objects.create(
        name="Testing",
        description="Test category"
    )


# ---------------------------------------------------------
# TEST MODEL CREATION
# ---------------------------------------------------------
@pytest.mark.django_db
def test_create_category(category_fixture):

    assert category_fixture.name == "Testing"


# ---------------------------------------------------------
# TEST __str__
# ---------------------------------------------------------
@pytest.mark.django_db
def test_category_str(category_fixture):

    assert str(category_fixture) == "Testing"


# ---------------------------------------------------------
# TEST DEFAULT VALUE
# ---------------------------------------------------------
@pytest.mark.django_db
def test_book_default_status(category_fixture):

    book = Book.objects.create(
        title="Test",
        description="Desc",
        price=100,
        category=category_fixture
    )

    assert book.status == "available"


# ---------------------------------------------------------
# PARAMETRIZED TEST
# ---------------------------------------------------------
@pytest.mark.parametrize(
    "price",
    [100, 200, 300]
)
@pytest.mark.django_db
def test_book_price(price, category_fixture):

    book = Book.objects.create(
        title="Book",
        description="Text",
        price=price,
        category=category_fixture
    )

    assert book.price == price


# ---------------------------------------------------------
# TEST UNIQUE FIELD
# ---------------------------------------------------------
@pytest.mark.django_db
def test_unique_category():

    Category.objects.create(
        name="Unique",
        description="Desc"
    )

    with pytest.raises(Exception):

        Category.objects.create(
            name="Unique",
            description="Another"
        )


# ---------------------------------------------------------
# TEST RELATIONSHIP
# ---------------------------------------------------------
@pytest.mark.django_db
def test_book_author_relation(category_fixture):

    author = Author.objects.create(
        first_name="Tom",
        last_name="Lee",
        email="tom@example.com"
    )

    book = Book.objects.create(
        title="Django",
        description="Guide",
        price=300,
        category=category_fixture
    )

    book.authors.add(author)

    assert author in book.authors.all()


# =========================================================
# ЗАВДАННЯ 6
# HTTP TESTS
# =========================================================

from django.urls import reverse


# ---------------------------------------------------------
# DJANGO HTTP TEST
# ---------------------------------------------------------
@pytest.mark.django_db
def test_home_page(client):

    response = client.get("/")

    assert response.status_code == 200


# ---------------------------------------------------------
# DJANGO 404 TEST
# ---------------------------------------------------------
@pytest.mark.django_db
def test_404_page(client):

    response = client.get("/wrong-url/")

    assert response.status_code == 404


# ---------------------------------------------------------
# FLASK ROUTE
# ---------------------------------------------------------
@app.route("/api/books")
def get_books():

    return {"message": "Books list"}


# ---------------------------------------------------------
# FLASK HTTP TEST
# ---------------------------------------------------------
def test_flask_route():

    tester = app.test_client()

    response = tester.get("/api/books")

    assert response.status_code == 200


# ---------------------------------------------------------
# FLASK POST TEST
# ---------------------------------------------------------
@app.route("/api/add", methods=["POST"])
def add_book():

    return {"success": True}, 201


def test_flask_post():

    tester = app.test_client()

    response = tester.post("/api/add")

    assert response.status_code == 201


# =========================================================
# ЗАВДАННЯ 7
# MOCK TESTS + COVERAGE
# =========================================================

from unittest.mock import patch
import requests


# ---------------------------------------------------------
# ФУНКЦІЯ HTTP ЗАПИТУ
# ---------------------------------------------------------
def fetch_data():

    response = requests.get(
        "https://example.com/api"
    )

    return response.status_code


# ---------------------------------------------------------
# MOCK EXTERNAL API
# ---------------------------------------------------------
@patch("requests.get")
def test_fetch_data(mock_get):

    mock_get.return_value.status_code = 200

    status = fetch_data()

    assert status == 200

    mock_get.assert_called_once_with(
        "https://example.com/api"
    )


# ---------------------------------------------------------
# ФУНКЦІЯ З RANDOM
# ---------------------------------------------------------
import random


def generate_number():

    return random.randint(1, 10)


# ---------------------------------------------------------
# MOCK RANDOM
# ---------------------------------------------------------
@patch("random.randint")
def test_generate_number(mock_randint):

    mock_randint.return_value = 5

    number = generate_number()

    assert number == 5

    mock_randint.assert_called_once_with(
        1,
        10
    )


# =========================================================
# COVERAGE COMMAND
# =========================================================

"""
Запуск coverage:

pytest --cov

Приклад coverage report:

Name                 Stmts   Miss   Cover
------------------------------------------
models.py               80      5     94%
tests.py                60      2     97%

Пояснення:
Stmts  - кількість рядків коду
Miss   - кількість непокритих рядків
Cover  - відсоток покриття тестами
"""