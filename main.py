from selenium import webdriver
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
import pandas as pd
import time
import logging

logging.basicConfig(
    filename="project.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

logging.info("Project started")

driver = webdriver.Chrome()
driver.get("https://books.toscrape.com/")
time.sleep(2)

titles = []
prices = []
ratings = []

while True:
    soup = BeautifulSoup(driver.page_source, "html.parser")
    products = soup.find_all("article", class_="product_pod")

    for p in products:
        title = p.h3.a["title"]
        price = p.find("p", class_="price_color").text
        rating = p.p["class"][1]

        titles.append(title)
        prices.append(price)
        ratings.append(rating)

    try:
        next_btn = driver.find_element(By.LINK_TEXT, "next")
        next_btn.click()
        time.sleep(2)
    except:
        break

driver.quit()
logging.info("Scraping completed")

data = pd.DataFrame({
    "Title": titles,
    "Price": prices,
    "Rating": ratings
})

data.drop_duplicates(inplace=True)
data["Price"] = data["Price"].str.replace("£", "").astype(float)

rating_map = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

data["Rating"] = data["Rating"].map(rating_map)

data.fillna(data.mean(numeric_only=True), inplace=True)

data["Price_Category"] = pd.cut(
    data["Price"],
    bins=[0, 20, 40, 60, 100],
    labels=["Low", "Medium", "High", "Premium"]
)

data = data.sort_values(by="Rating", ascending=False)

data.to_csv("clean_books_dataset.csv", index=False)

logging.info(f"Dataset saved with {len(data)} records")
print("Done")