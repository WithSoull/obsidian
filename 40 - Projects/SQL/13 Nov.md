# SQL: что повторить

## Строковые значения

Строковые значения пиши в одинарных кавычках. Без кавычек `Y` воспринимается как имя столбца.

```sql
SELECT product_id
FROM Products
WHERE low_fats = 'Y'
  AND recyclable = 'Y';
```
## NULL

**NULL** означает отсутствие значения. Проверяй его через `IS NULL` или `IS NOT NULL`.

Сравнение `NULL != 2` даёт `UNKNOWN`. Условие в `WHERE` пропускает только строки с результатом `TRUE`, поэтому клиентов без пригласившего нужно включить отдельно:

```sql
SELECT name
FROM Customer
WHERE referee_id != 2
   OR referee_id IS NULL;
```

## Удаление повторений

**DISTINCT** убирает повторяющиеся строки результата. Если выбрать только автора, каждый автор появится один раз, независимо от числа просмотров.

```sql
SELECT DISTINCT author_id AS id
FROM Views
WHERE author_id = viewer_id
ORDER BY id;
```

## Длина текста

В PostgreSQL используй **LENGTH**, а не `LEN`. Для текста функция считает символы, включая пробелы и знаки препинания.

```sql
SELECT tweet_id
FROM Tweets
WHERE LENGTH(content) > 15;
```