import requests
from pyexpat.errors import messages
import os
from dotenv import load_dotenv
#from scraper import fetch_website_contents
from IPython.display import Markdown, display
from openai import OpenAI
import feedparser
import tweepy

RSS_URL = "https://www.espn.com/espn/rss/soccer/news"

def fetch_espn_rss(limit=2):
    feed = feedparser.parse(RSS_URL)

    news_list = []  # will store all news items as dictionaries

    for entry in feed.entries[:limit]:
        title = entry.get("title", "")
        summary = entry.get("summary", "")
        link = entry.get("link", "")
        published = entry.get("published", "")

        # ✅ This dictionary is what you pass to ChatGPT later
        news = {
            "title": title,
            "summary": summary,
            "link": link,
            "published": published
        }

        news_list.append(news)

    return news_list

use_this_parser_for_espn = fetch_espn_rss(limit=3)

if __name__ == "__main__":
    latest_news = use_this_parser_for_espn

    for news in latest_news:
        print(news)  # for testing only



load_dotenv(override=True)
api_key = os.getenv('OPENAI_API_KEY')

# Check the key

if not api_key:
    print("No API key was found - please head over to the troubleshooting notebook in this folder to identify & fix!")
elif not api_key.startswith("sk-proj-"):
    print("An API key was found, but it doesn't start sk-proj-; please check you're using the right key - see troubleshooting notebook")
elif api_key.strip() != api_key:
    print("An API key was found, but it looks like it might have space or tab characters at the start or end - please remove them - see troubleshooting notebook")
else:
    print("API key found and looks good so far!")


# Declaring the OpenAI client

openai = OpenAI()

#response = openai.chat.completions.create(model="gpt-5-nano", messages=messages)
#response.choices[0].message.content

# defining the system prompt 

# Define our system prompt - you can experiment with this later, changing the last sentence to 'Respond in markdown in Spanish."

system_prompt = """
You are a hilariously snarky journalist and a SEO writer that analyzes the contents of a website given to you through a list, there is title 
provided and link you can follow to futher get deep informatiion, Act like someone who has a very deep interest in football and write like a 
true fan - respond just with the markdown.
"""

# defining the user prompt 

# Define our user prompt

user_prompt_prefix = """

Summarise the information given in {use_this_parser_for_espn} the summarised content will be used as tweet as a
tweet in football account, that means you are to act like a social media handler, please try to be like someone who  
has deep football knowledge in the summarisation. Please remember that summarsiation is for twitter which 
has a word limit. Please use emojis where necessary.
"""

# See how this function creates exactly the format above
messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_prefix + str(use_this_parser_for_espn)}
    ]

response = openai.chat.completions.create(model="gpt-4.1-nano", messages=messages)
final_response = response.choices[0].message.content
print(final_response)

# loading twitter api keys

client = tweepy.Client(
    consumer_key=os.getenv("TWITTER_API_KEY"),
    consumer_secret=os.getenv("TWITTER_API_SECRET"),
    access_token=os.getenv("TWITTER_ACCESS_TOKEN"),
    access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET")

)


def post_tweet(content):
    try:
        client.create_tweet(text=content)
        print("Tweet posted successfully!")
    except Exception as e:
        print(f"An error occurred: {e}")
        
    
post_tweet(final_response)
#End of AI bot for twitter
