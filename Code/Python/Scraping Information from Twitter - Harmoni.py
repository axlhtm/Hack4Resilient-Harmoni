import tweepy
import pandas as pd

# Your credentials from the Twitter Developer Portal
#bearer_token = "AAAAAAAAAAAAAAAAAAAAANU83gEAAAAAI4ZzZ8ZZDNeX3JymCbPSCb%2BkIjo%3DHq1QNaVSe3fgTIpsUu6YOOkxGbgkTHS1yXjIiTifnKjXr2PMlB"
bearer_token = "AAAAAAAAAAAAAAAAAAAAAJBE3gEAAAAAcwW3QEWWeW0vsacFwI3lfibb7JY%3D6qEK9sU9QBuK0PNlOFd4iqPXJueQr1E833Lanvq3ELEzRPqm0M"

client = tweepy.Client(bearer_token=bearer_token)

# Search recent tweets about "Banjir Jakarta" in Indonesian
query = "(banjir rob jakarta) -is:retweet lang:id"


tweets = client.search_recent_tweets(
    query=query,
    max_results=20,  # up to 100 per request
    tweet_fields=["created_at", "geo", "lang", "author_id"],
    expansions=["geo.place_id", "author_id"],
    place_fields=["full_name", "country", "geo"],
    user_fields=["username"]
)

# Map place_id to place details
places = {p["id"]: p for p in tweets.includes.get("places", [])}
users = {u["id"]: u for u in tweets.includes.get("users", [])}

# Store tweets in a list of dictionaries
tweets_data = []

for tweet in tweets.data:
    place_info = None
    coords = (None, None)

    if tweet.geo and "place_id" in tweet.geo:
        place_info = places.get(tweet.geo["place_id"])
        if place_info and "geo" in place_info and "bbox" in place_info["geo"]:
            bbox = place_info["geo"]["bbox"]
            lon = (bbox[0] + bbox[2]) / 2
            lat = (bbox[1] + bbox[3]) / 2
            coords = (lat, lon)

    tweets_data.append({
        "datetime": tweet.created_at,
        "username": users[tweet.author_id].username if tweet.author_id in users else None,
        "text": tweet.text,
        "lat": coords[0],
        "lon": coords[1],
        "location_name": place_info["full_name"] if place_info else None,
        "country": place_info["country"] if place_info else None
    })

# Create DataFrame
df = pd.DataFrame(tweets_data)

# Save to CSV
df.to_csv("banjir_jakarta_tweets_date_7.csv", index=False, encoding="utf-8")


