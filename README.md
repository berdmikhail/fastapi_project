# FastAPI Microservices: ToDo & ShortURL

Два микросервиса на **FastAPI**: список задач **ToDo** и сокращение ссылок **ShortURL**. Данные хранятся в SQLite. Для запуска используется Docker, а для сохранения данных - именованные тома.

## Структура проекта

* ToDo/
    * Dockerfile
    * main.py
    * requirements.txt
* ShortURL/
    * Dockerfile
    * main.py
    * requirements.txt
* .gitignore
* README.md

## Образы на Docker Hub

* **ToDo:** [berdmikhail/todo-service](https://hub.docker.com/r/berdmikhail/todo-service)
* **ShortURL:** [berdmikhail/shorturl-service](https://hub.docker.com/r/berdmikhail/shorturl-service)

---

## Запуск через Docker

### Создание томов

```bash
docker volume create todo_data
docker volume create shorturl_data
```

### Сборка образов

Если нужно самостоятельно собрать образы, выполнить из корневой папки проекта:

```bash
docker build -t berdmikhail/todo-service:latest ToDo/
docker build -t berdmikhail/shorturl-service:latest ShortURL/
```

### Запуск контейнеров

```bash
docker run -d --name todo_service -p 8000:80 -v todo_data:/app/data berdmikhail/todo-service:latest
docker run -d --name shorturl_service -p 8001:80 -v shorturl_data:/app/data berdmikhail/shorturl-service:latest
```

### Проверка контейнеров

```bash
docker ps
docker logs todo_service
docker logs shorturl_service
```

### Перезапуск контейнеров

```bash
docker restart todo_service shorturl_service
```

Данные SQLite сохраняются в именованных томах после перезапуска и удаления контейнеров, если сами тома не удаляются.

### Остановка контейнеров

```bash
docker stop todo_service shorturl_service
```

---

## Локальный запуск без Docker

Для каждого сервиса необходимо открыть отдельный терминал в корневой папке проекта. Перед локальным запуском нужно остановить Docker-контейнеры, если они занимают порты 8000 и 8001.

### ToDo

```bash
cd ToDo
pip install -r requirements.txt
uvicorn main:app --port 8000
```

### ShortURL

```bash
cd ShortURL
pip install -r requirements.txt
uvicorn main:app --port 8001
```

---

## Документация API

После запуска интерактивная документация Swagger UI доступна по адресам:

* **ToDo:** http://localhost:8000/docs
* **ShortURL:** http://localhost:8001/docs

### ToDo

* `POST /items` - создание новой задачи
* `GET /items` - получение списка всех задач
* `GET /items/{item_id}` - получение задачи по ID
* `PUT /items/{item_id}` - обновление задачи по ID
* `DELETE /items/{item_id}` - удаление задачи по ID

### ShortURL

* `POST /shorten` - создание короткой ссылки из полного URL
* `GET /{short_id}` - перенаправление на исходный URL
* `GET /stats/{short_id}` - получение информации о сокращённой ссылке
