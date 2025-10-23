import requests

def get_latest_news(limit=5):
    try:
        url = "https://min-api.cryptocompare.com/data/v2/news/?lang=EN"
        response = requests.get(url)
        data = response.json()

        if "Data" not in data:
            return ["⚠️ Unable to fetch news at the moment."]

        news_list = []
        for article in data["Data"][:limit]:
            title = article.get("title", "No title")
            source = article.get("source", "Unknown source")
            published = article.get("published_on", 0)
            published_time = f"⏰ Published: <b>{article.get('published_on')}</b>"

            formatted = (
                f"🧾 <b>{title}</b>\n"
                f"🏦 Source: {source}\n"
                f"🔗 Link: {article.get('url')}\n"
            )
            news_list.append(formatted)

        return news_list

    except Exception as e:
        return [f"⚠️ Error fetching news: {str(e)}"]
