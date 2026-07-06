import pandas as pd
import time
import random
from bs4 import BeautifulSoup as sp
from datetime import datetime

from utils import configure_logging, delay_execution

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

import logging

logger = logging.getLogger(__name__)

today_date = (datetime.now()).strftime("%B %m, %Y - %H:%M %p")

# Set up ChromeDriver service / automatically managed webdriver
service = Service(ChromeDriverManager().install())

# Configure Chrome browser options
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")  # Start the browser maximized
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# Initialize WebDriver with service and options
driver = webdriver.Chrome(service=service, options=options)

# List of search terms (Rolex watch families)
search_names = [
    "Air-King",
    "Land-Dweller",
    # "Day-Date",
    # "Sky-Dweller",
    # "Lady-Datejust",
    # "Datejust",
    # "Oyster Perpetual",
    # "Cosmograph Daytona",
    # "Submariner",
    # "Sea-Dweller",
    # "Deepsea",
    # "GMT-Master II",
    # "Yacht-Master",
    # "1908",
    # "Explorer"
]

html = {}


def scrape_page(driver, family_name):
    # Load the search page for the given family name
    driver.get(f"https://www.rolex.com/en-us/search?q={family_name}")

    wait = WebDriverWait(driver, 10)  # Set up explicit wait

    # Wait for the "View more" button to be clickable
    logger.info(f"Waiting for View more button to load..")
    view_more = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(text(), 'View more')]")
        )
    )
    logger.info(f"View more is loaded..")

    # Count the number of "View more" buttons on the page
    view_more_buttons = len(
        driver.find_elements(By.XPATH, "//button[contains(text(), 'View more')]")
    )
    logger.info(f"view more buttons: {view_more_buttons}")

    # If there are two "View more" buttons, click one
    if view_more_buttons == 2:
        view_more.click()
        logger.info("View more clicked..")
    else:
        logger.info("No more view more..")

    delay_execution(delay=2.5)
    scroll_down(driver)


def scroll_down(driver):
    wait = WebDriverWait(driver, 10)

    # Get the total height of the page
    page_height = driver.execute_script("return document.body.scrollHeight;")
    logger.info(page_height)
    current_height = 0

    while current_height < page_height:
        driver.execute_script("""window.scrollBy({top: 2500, behavior: 'smooth'})""")
        time.sleep(random.uniform(0.2, 0.5))  # Introduce a short delay
        current_height = driver.execute_script("return window.pageYOffset")
        page_height = driver.execute_script("return document.body.scrollHeight;")

        # Stop scrolling if the remaining height is less than 4000
        if page_height - current_height < 4000:
            current_height = page_height + 4000

    logger.info("Loading all watches..")

    # Wait until the list of watches is visible
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "ul.watches li")))


def main():
    for family in search_names:
        logger.info(f"DATE: - {today_date}")
        logger.info(f"SCRAPING FAMILY: {family}")

        delay = random.uniform(2, 5)
        for i in range(round(delay), 0, -1):
            logger.info(f"Opening search in: {i}")
            time.sleep(1)

        scrape_page(driver, family)
        delay_execution(delay=2.5)

        try:
            # Save the page source HTML
            page_source = driver.page_source
            html[family] = {"html": f"{page_source}"}
            logger.info(f"Source page saved for: {family}")
        except Exception as e:
            logger.error(f"Failed to save source. {e}")

    logger.info("Quitting driver..")
    driver.quit()

    # Process the saved HTML data
    logger.info("Processing the HTML data")

    try:
        # Parse HTML data using BeautifulSoup
        for family in search_names:
            html[family] = {"parsed": sp(html[family]["html"], "html.parser")}
        logger.info("Successfully parsed html.")
    except Exception as e:
        logger.error(f"Error in parsing html: {e}")

    try:
        # Extract watch details (list items) from HTML
        li_list = [
            li
            for family in search_names
            for li in html[family]["parsed"].find("ul", class_="watches").find_all("li")
        ]
        logger.info("Successfully stored li lists.")
    except Exception as e:
        logger.error(f"Error in extracting li in html: {e}")

    logger.info(li_list)

    # List to store extracted watch details
    watch_dict = []

    try:
        # Extract required details from each watch list item
        for li in li_list:
            rmc = li.find("a", href=True)["href"].strip().split("/")[-1]

            price_el = li.find(class_="price")
            family_el = li.find(
                class_="css-30zqv0-WatchCard-Title-text-body50-text-bold e1wd4zgb6"
            )
            if price_el is None or family_el is None:
                logger.warning(f"Skipping li missing price/family: {rmc}")
                continue

            price = price_el.text
            family = family_el.text
            is_new_model = li.find("h3")
            new_model = is_new_model.get_text(strip=True) if is_new_model else ""
            image_links = li.find("img")["srcset"].strip().split(", ")
            img_link = (
                next((img for img in image_links if "1200" in img), None)
                .strip()
                .split(" ")[0]
                .strip()
            )

            # Append the extracted details to the list
            watch_dict.append(
                {
                    "Family": family,
                    "RMC": rmc,
                    "PRICE": price,
                    "New Model": new_model,
                    "Image Link": img_link,
                }
            )

        logger.info("Successfully converted to list-dict"),
    except Exception as e:
        logger.error(f"Error in creating list-dict. {e}")

    # Convert the extracted data to a DataFrame
    try:
        df = pd.DataFrame(watch_dict)
        logger.info("Stored as a DataFrame")
    except Exception as e:
        logger.error(f"Error converting to DF. {e}")

    # Saving file to excel
    df.to_excel("test_sample.xlsx", index=False)


if __name__ == "__main__":
    configure_logging(log_name="scraping_2")
    main()
