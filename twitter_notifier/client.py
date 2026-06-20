import logging
from typing import Optional, List, Dict, Any
import tweepy
from .config import get_twitter_credentials

logger = logging.getLogger("twitter_notifier")

class TwitterNotifier:
    """
    A wrapper around Tweepy for fetching tweets and displaying them.
    Reads credentials automatically from the configured environment files.
    """
    def __init__(self, env_path: Optional[str] = None):
        """
        Initializes the Twitter client.
        
        Args:
            env_path: Optional custom path to a .env file.
        """
        self.creds = get_twitter_credentials(env_path)
        self.bearer_token = self.creds.get("TWITTER_BEARER_TOKEN")
        self.api_key = self.creds.get("TWITTER_API_KEY")
        self.api_secret = self.creds.get("TWITTER_API_SECRET")
        self.access_token = self.creds.get("TWITTER_ACCESS_TOKEN")
        self.access_token_secret = self.creds.get("TWITTER_ACCESS_TOKEN_SECRET")
        
        self.client = None
        self._init_client()

    def _init_client(self):
        """Initializes the Tweepy Client for API v2."""
        # Clean placeholders
        for key in ["TWITTER_BEARER_TOKEN", "TWITTER_API_KEY", "TWITTER_API_SECRET", "TWITTER_ACCESS_TOKEN", "TWITTER_ACCESS_TOKEN_SECRET"]:
            val = self.creds.get(key, "")
            if val and "your_" in val:
                self.creds[key] = None
        
        self.bearer_token = self.creds.get("TWITTER_BEARER_TOKEN") or None
        self.api_key = self.creds.get("TWITTER_API_KEY") or None
        self.api_secret = self.creds.get("TWITTER_API_SECRET") or None
        self.access_token = self.creds.get("TWITTER_ACCESS_TOKEN") or None
        self.access_token_secret = self.creds.get("TWITTER_ACCESS_TOKEN_SECRET") or None

        if not self.bearer_token:
            logger.warning(
                "TWITTER_BEARER_TOKEN is not configured. Some read-only "
                "API v2 queries might fail unless other authorization is provided."
            )

        try:
            self.client = tweepy.Client(
                bearer_token=self.bearer_token,
                consumer_key=self.api_key,
                consumer_secret=self.api_secret,
                access_token=self.access_token,
                access_token_secret=self.access_token_secret
            )
        except Exception as e:
            logger.error(f"Failed to initialize Tweepy Client: {e}")
            raise

    def fetch_user_tweets(self, username: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Fetches the recent tweets of a given user.
        
        Args:
            username: The Twitter handle (without the '@').
            max_results: The number of tweets to fetch (between 5 and 100).
            
        Returns:
            A list of formatted tweet dictionaries.
        """
        if not self.client:
            raise ValueError("Tweepy client is not initialized.")
            
        # Clean username if prefix '@' is passed
        username = username.lstrip('@')
        
        try:
            # 1. Resolve username to user ID
            user_response = self.client.get_user(username=username)
            if not user_response.data:
                raise ValueError(f"Twitter user '{username}' not found.")
                
            user_id = user_response.data.id
            user_name_actual = user_response.data.name
            
            # 2. Fetch the user's recent tweets
            tweets_response = self.client.get_users_tweets(
                id=user_id,
                max_results=max_results,
                tweet_fields=["created_at", "public_metrics"],
                exclude=["retweets", "replies"]  # default fetch original tweets
            )
            
            return self._format_response(tweets_response, username, user_name_actual)
            
        except Exception as e:
            logger.error(f"Error fetching tweets for user {username}: {e}")
            raise

    def search_tweets(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Searches recent tweets matching a query.
        
        Args:
            query: The search term or query string (e.g., 'python', '#coding').
            max_results: The number of tweets to retrieve.
            
        Returns:
            A list of formatted tweet dictionaries.
        """
        if not self.client:
            raise ValueError("Tweepy client is not initialized.")
            
        try:
            tweets_response = self.client.search_recent_tweets(
                query=query,
                max_results=max_results,
                tweet_fields=["created_at", "author_id", "public_metrics"],
                expansions=["author_id"]
            )
            
            # Create a user lookup map from expansion data
            users_map = {}
            if tweets_response.includes and "users" in tweets_response.includes:
                for u in tweets_response.includes["users"]:
                    users_map[u.id] = (u.username, u.name)
            
            formatted_tweets = []
            if tweets_response.data:
                for tweet in tweets_response.data:
                    username, name = users_map.get(tweet.author_id, ("unknown", "Unknown"))
                    public_metrics = getattr(tweet, "public_metrics", {})
                    formatted_tweets.append({
                        "id": tweet.id,
                        "text": tweet.text,
                        "created_at": tweet.created_at.isoformat() if tweet.created_at else None,
                        "author_username": username,
                        "author_name": name,
                        "retweet_count": public_metrics.get("retweet_count", 0),
                        "reply_count": public_metrics.get("reply_count", 0),
                        "like_count": public_metrics.get("like_count", 0),
                        "quote_count": public_metrics.get("quote_count", 0),
                        "url": f"https://twitter.com/{username}/status/{tweet.id}"
                    })
            return formatted_tweets
            
        except Exception as e:
            logger.error(f"Error searching tweets for query '{query}': {e}")
            raise

    def _format_response(self, tweets_response: Any, username: str, name: str) -> List[Dict[str, Any]]:
        """Helper to format Tweepy responses into clean dictionaries."""
        formatted_tweets = []
        if tweets_response.data:
            for tweet in tweets_response.data:
                public_metrics = getattr(tweet, "public_metrics", {})
                formatted_tweets.append({
                    "id": tweet.id,
                    "text": tweet.text,
                    "created_at": tweet.created_at.isoformat() if tweet.created_at else None,
                    "author_username": username,
                    "author_name": name,
                    "retweet_count": public_metrics.get("retweet_count", 0),
                    "reply_count": public_metrics.get("reply_count", 0),
                    "like_count": public_metrics.get("like_count", 0),
                    "quote_count": public_metrics.get("quote_count", 0),
                    "url": f"https://twitter.com/{username}/status/{tweet.id}"
                })
        return formatted_tweets
