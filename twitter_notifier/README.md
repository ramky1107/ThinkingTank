# twitter_notifier

A simple, reusable Python library to fetch tweets using the Twitter (X) API v2 and format them for notifications.

## Features

- Read Twitter credentials automatically from a private environment configuration (`.env`).
- Fetch the latest tweets from any Twitter account using a username.
- Search recent tweets matching specific keywords or hashtags.
- Returns fully parsed dictionaries containing tweet metadata, public metrics (likes, retweets), and URL links.

---

## 1. Setup Credentials

The library reads credentials from a `.env` file. By default, it expects a `.env` file at the root of the workspace:
`D:/Personal/Code/githubRepo/.env`

Ensure the file contains the following details:

```env
# Twitter API Credentials
TWITTER_BEARER_TOKEN="your_bearer_token_here"
TWITTER_API_KEY="your_api_key_here"
TWITTER_API_SECRET="your_api_secret_here"
TWITTER_ACCESS_TOKEN="your_access_token_here"
TWITTER_ACCESS_TOKEN_SECRET="your_access_token_secret_here"
```

*Note: For read-only actions like fetching user tweets or searching recent tweets, only `TWITTER_BEARER_TOKEN` is strictly required for Twitter API v2. However, it is recommended to set all keys.*

---

## 2. Environment Resolution Order

When you instantiate the notifier, it resolves credentials using the following hierarchy:
1. An explicit file path passed directly to the constructor: `TwitterNotifier(env_path="path/to/.env")`
2. An environment variable named `TWITTER_ENV_PATH` pointing to the `.env` file path.
3. The designated private workspace file: `D:/Personal/Code/githubRepo/.env`
4. A `.env` file in the current working directory.
5. System environment variables already present in the OS environment.

---

## 3. Quickstart & Usage

### Initialize the Notifier

```python
from twitter_notifier import TwitterNotifier

# 1. Using the default workspace .env path automatically
notifier = TwitterNotifier()

# 2. Or specify a custom path manually
# notifier = TwitterNotifier(env_path="D:/Personal/Code/githubRepo/.env")
```

### Fetch Latest Tweets from a Username

```python
# Fetch the 5 latest tweets from Twitter handle @TwitterDev
tweets = notifier.fetch_user_tweets(username="TwitterDev", max_results=5)

for tweet in tweets:
    print(f"[{tweet['created_at']}] @{tweet['author_username']}: {tweet['text']}")
    print(f"Likes: {tweet['like_count']} | Retweets: {tweet['retweet_count']}")
    print(f"Link: {tweet['url']}")
    print("-" * 40)
```

### Search Recent Tweets by Query

```python
# Search for the 5 latest tweets matching "Python"
tweets = notifier.search_tweets(query="Python", max_results=5)

for tweet in tweets:
    print(f"Author: {tweet['author_name']} (@{tweet['author_username']})")
    print(f"Text: {tweet['text']}")
    print(f"Link: {tweet['url']}")
    print("-" * 40)
```
