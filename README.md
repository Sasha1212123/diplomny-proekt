# Procurement Backend

Backend-приложение для автоматизации закупок в розничной сети на Django REST Framework.

---

## 📌 Описание

Сервис реализует REST API для работы с каталогом товаров, корзиной и заказами.
Поддерживает пользователей (покупателей) и поставщиков.

---

## ⚙️ Функциональность

* Регистрация и авторизация пользователей через API
* Восстановление пароля по email
* Просмотр каталога товаров от разных поставщиков
* Настраиваемые характеристики товаров
* Импорт товаров из YAML-файла
* Работа с корзиной (добавление / удаление товаров)
* Оформление заказа
* Отправка email клиенту и администратору
* Просмотр списка заказов и деталей заказа
* Изменение статуса заказа
* API для поставщика:

  * включение / выключение магазина
  * получение списка заказов

---

## 🚀 Установка и запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Linux / macOS
# .venv\Scripts\activate   # Windows

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## 🔐 Авторизация

Для защищённых эндпоинтов используется токен:

```
Authorization: Token <your_token>
```

---

## 📡 Основные эндпоинты

### Аутентификация

* `POST /api/auth/register/`
* `POST /api/auth/login/`
* `POST /api/auth/password-reset/request/`
* `POST /api/auth/password-reset/confirm/`

### Товары

* `GET /api/products/`
* `GET /api/products/<id>/`

### Импорт

* `POST /api/import/`

### Корзина

* `GET /api/basket/`
* `POST /api/basket/items/`
* `DELETE /api/basket/items/<id>/`

### Контакты

* `GET /api/contacts/`
* `POST /api/contacts/`
* `DELETE /api/contacts/<id>/`

### Заказы

* `POST /api/orders/confirm/`
* `GET /api/orders/`
* `GET /api/orders/<id>/`
* `PATCH /api/orders/<id>/status/`

### Поставщик

* `GET /api/supplier/orders/`
* `PATCH /api/supplier/shop/state/`

---

## 🧪 Примеры запросов

### Регистрация

```json
{
  "username": "testuser",
  "email": "test@test.com",
  "password": "Test12345"
}
```

### Добавление в корзину

```json
{
  "product_info": 1,
  "quantity": 1
}
```

### Подтверждение заказа

```json
{
  "contact_id": 1
}
```

---

## 📦 Импорт товаров

Загрузка выполняется через endpoint:

```
POST /api/import/
```

Тип запроса: `multipart/form-data`
Поле: `file`

Пример файла:
`samples/sample_price_list.yaml`

---

## 🛠 Технологии

* Python 3
* Django
* Django REST Framework

---

## 📁 Структура проекта

* `catalog` — товары и категории
* `orders` — заказы и корзина
* `users` — пользователи
* `api` — API логика
* `samples` — примеры YAML

---

## ✅ Статус проекта

Проект полностью реализует базовую часть дипломного задания:

* ✔ работающие API endpoint'ы
* ✔ полный пользовательский сценарий
* ✔ импорт товаров
* ✔ оформление заказов

---
