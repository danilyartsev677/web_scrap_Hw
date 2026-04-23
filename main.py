import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

## Определяем список ключевых слов:
KEYWORDS = ['дизайн', 'фото', 'web', 'python']

def parse_habr_fresh(keywords, url='https://habr.com/ru/all/'):
    """
    Парсит страницу со свежими статьями на Хабре
    и возвращает статьи, содержащие хотя бы одно из ключевых слов
    """

    # Заголовки, чтобы нас не заблокировали как бота
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Ошибка при запросе: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')

    # Находим все карточки статей
    # На Хабре статьи обернуты в теги <article> с классом, содержащим 'tm-articles-list'
    articles = soup.find_all('article', class_=re.compile(r'tm-articles-list'))

    results = []

    for article in articles:
        # Извлекаем заголовок и ссылку
        title_tag = article.find('a', class_='tm-title__link')
        if not title_tag:
            continue

        title = title_tag.get_text(strip=True)
        link = title_tag.get('href')
        # Добавляем домен, если ссылка относительная
        if link and link.startswith('/'):
            link = f'https://habr.com{link}'

        # Извлекаем дату публикации
        time_tag = article.find('time')
        if time_tag and time_tag.get('datetime'):
            date_str = time_tag.get('datetime')[:10]  # Берём только дату: 2026-04-24
        else:
            # Фолбэк: ищем текст вида "Х минут назад"
            date_text = article.find('span', class_=re.compile(r'tm-articles-list__time'))
            date_str = date_text.get_text(strip=True) if date_text else 'неизвестно'

        # Извлекаем текст превью (описание статьи + теги)
        preview_parts = []

        # Теги/хабы
        hubs = article.find('ul', class_='tm-hubs')
        if hubs:
            preview_parts.append(hubs.get_text(separator=' ', strip=True))

        # Основное описание
        lead = article.find('div', class_='article-formatted-body')
        if lead:
            preview_parts.append(lead.get_text(separator=' ', strip=True))

        # Кнопка "Читать далее" и прочий текст
        for tag in article.find_all(class_=re.compile(r'tm-article-snip-p')):
            text = tag.get_text(separator=' ', strip=True)
            if text and text != 'Читать далее':
                preview_parts.append(text)

        preview_text = ' '.join(preview_parts).lower()

        # Поиск ключевых слов (регистронезависимый)
        if any(keyword.lower() in preview_text for keyword in keywords):
            results.append(f"{date_str} – {title} – {link}")

    return results


if __name__ == '__main__':
    print(f"🔍 Поиск статей по ключевым словам: {KEYWORDS}\n")

    articles = parse_habr_fresh(KEYWORDS)

    if articles:
        for article in articles:
            print(article)
    else:
        print("❌ Статьи, соответствующие критериям, не найдены.")