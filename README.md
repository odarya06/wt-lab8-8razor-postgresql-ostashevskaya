# WT-8. Razor Pages + PostgreSQL + Entity Framework Core

Веб-приложение «Складской учёт» на ASP.NET Core 8 (Razor Pages), переведённое
с хранения данных в памяти (`ProductStore`) на PostgreSQL через Entity Framework Core.
Предметная область — склад, основная сущность — `Product` (товар).
Проект является развитием лабораторной работы WT-5.

## Возможности

- главная страница со сводной статистикой по складу;
- каталог товаров в виде карточек и таблицы;
- добавление, просмотр, редактирование и удаление товара (CRUD);
- поиск по наименованию и артикулу (LINQ + `EF.Functions.ILike`);
- валидация модели и уникальность артикула;
- хранение данных в PostgreSQL;
- миграции EF Core (`InitialCreate`, `AddProductDescription`);
- автоматическое применение миграций при запуске;
- запуск в Docker и конфигурация для Render.

## Архитектура

```
Razor Pages
    ↓
PageModel
    ↓
AppDbContext
    ↓
Entity Framework Core
    ↓
PostgreSQL
```

## Структура проекта

```
Data/AppDbContext.cs                    контекст EF Core и конфигурация модели
Migrations/                             миграции InitialCreate и AddProductDescription
Models/Product.cs                       модель товара
Pages/Index.cshtml(.cs)                 главная страница
Pages/Products/Index.cshtml(.cs)        каталог и поиск
Pages/Products/Create.cshtml(.cs)       создание товара
Pages/Products/Details.cshtml(.cs)      карточка товара
Pages/Products/Edit.cshtml(.cs)         редактирование
Pages/Products/Delete.cshtml(.cs)       удаление
Program.cs                              подключение PostgreSQL, EF Core и миграций
Dockerfile                              сборка и запуск в контейнере
render.yaml                             описание Web Service и PostgreSQL для Render
```

## Локальный запуск

Требуется .NET SDK 8.0 и PostgreSQL 16.

1. Создать базу данных `wt_lab8`.
2. Скопировать `appsettings.Development.json.example` в
   `appsettings.Development.json` и указать свой пароль PostgreSQL.
3. Выполнить:

```bash
dotnet restore
dotnet ef database update
dotnet run
```

Приложение слушает порт из переменной окружения `PORT` (по умолчанию `10000`):

- http://localhost:10000/
- http://localhost:10000/Products
- http://localhost:10000/Products/Create

Строка подключения в `appsettings.Development.json` в Git не попадает:
файл добавлен в `.gitignore`.

## Docker

```bash
docker build -t wt-lab8-8razor-postgresql .
docker run -p 10000:10000 \
  -e DATABASE_URL="postgres://user:password@host:5432/wt_lab8" \
  wt-lab8-8razor-postgresql
```

## Публикация на Render

В репозитории есть `render.yaml`: он описывает Web Service (runtime Docker)
и управляемый PostgreSQL, а строка подключения передаётся в приложение
через переменную окружения `DATABASE_URL`. Пароль в исходном коде не хранится.

## Ссылки

- GitHub: https://github.com/odarya06/wt-lab8-8razor-postgresql-ostashevskaya
- Render: добавляется после создания Web Service
