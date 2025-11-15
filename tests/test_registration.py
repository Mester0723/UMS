import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    add_user('nektery', 'nektery@gmail.com', 'nektery') 
    yield
    try:
        if os.path.exists('users.db'):
            os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection(setup_database):
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(connection):
    """Тест добавления нового пользователя."""
    success = add_user('testuser', 'testuser@example.com', 'password123')
    assert success is True, "Пользователь должен быть успешно добавлен."
    
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть найден в базе данных после добавления."

def test_add_nektery(setup_database):
    """Тест добавления пользователя с существующим логином (должен вернуть False)."""
    success = add_user('nektery', 'nektery0@gmail.com', 'nektery0')
    assert success is False, "Невозможно добавить пользователя с уже существующим логином."

def test_authenticate_successful(setup_database):
    """Тест успешной аутентификации пользователя."""
    auth_success = authenticate_user('nektery', 'nektery')
    assert auth_success is True, "Аутентификация с правильным логином и паролем должна быть успешна."

def test_authenticate_non_existent_user(setup_database):
    """Тест аутентификации несуществующего пользователя (должен вернуть False)."""
    auth_success = authenticate_user('non_existent', 'some_password')
    assert auth_success is False, "Аутентификация несуществующего пользователя должна завершиться неудачей."

def test_authenticate_wrong_password(setup_database):
    """Тест аутентификации пользователя с неправильным паролем (должен вернуть False)."""
    auth_success = authenticate_user('nektery', 'wrong_password')
    assert auth_success is False, "Аутентификация с неправильным паролем должна завершиться неудачей."

def test_display_users(setup_database, capsys, connection):
    """Тест отображения списка пользователей."""
    display_users()
    captured = capsys.readouterr()
    output = captured.out  
    assert 'Логин: nektery, Электронная почта: nektery@gmail.com' in output, "Список должен содержать 'nektery'."
    cursor = connection.cursor()
    cursor.execute("SELECT password FROM users WHERE username='nektery'")
    password = cursor.fetchone()[0]
    assert password not in output, "Пароли не должны отображаться в выводе."