import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re
from bs4 import BeautifulSoup
import asyncio
import time as t
# from selenium_stealth import stealth


# Code to extract all the data
def main(location):
    try:
        user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36'
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("user-agent={}".format(user_agent))
        
        driver = uc.Chrome(options=chrome_options)
        driver.get("https://www.rew.ca") 
        search_bar = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "listing_search_query"))
        )
        search_bar.click()    
        search_bar.send_keys(location)
        search_bar.send_keys(Keys.ENTER)
        # Listing arrays
        listing_prices = []
        listing_details = []
        WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, 'paginator-page'))
                )
        current_url = driver.current_url
        
        new_url = current_url + '?total_floor_area_from=500'
        driver.get(new_url)
        html = driver.page_source
        # Parsing page with BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        # Check the elements you're trying to use
    
        
        paginators = soup.find_all(class_='paginator-page')
        last_paginator = paginators[-1]
        number_of_pages = int(last_paginator.a.text)
        for _ in range(number_of_pages):
            # Refreshing BeautifulSoup parser
            uncleaned_listing_details = []
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Finding all the properties on the page
            properties = soup.find_all('div', class_='displaycard-body')

            for property in properties:
                # Appending the property prices
                price = property.find('div', class_='displaycard-title').text
                price_cleaned = re.sub(r'[^0-9]', "", price)
                
                # Appending arrays in the format of: [Bed, Bath, sqft]
                property_text = property.find('div', class_='displaycard-section clearfix')
                uncleaned_listing_details.append(property_text.text)
                
            # Creating a for loop to extract all the info
            for listing in uncleaned_listing_details:
                bedrooms = sum_bedrooms(listing)
                bathrooms = extract_bathrooms(listing)
                sqft = extract_sqft(listing)
                if bedrooms != None and bathrooms != None and sqft != None:
                    listing_details.append([bedrooms, bathrooms, sqft])
                    listing_prices.append(int(price_cleaned))
                
            # Finding the next page --> If there is no next page, break it
            next_page = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, "rewicon-angle-right"))
            )
            next_page[0].click()
            t.sleep(1)
    # Ending the webdriver
    finally:
        driver.close()
        driver.quit()
        print(listing_prices)
        print(listing_details)
        return listing_prices, listing_details

# Function to handle bedroom addition (e.g., '4 + 1')
def sum_bedrooms(s):
    bedroom_parts = re.findall(r'\d+ \+ \d+', s)
    if bedroom_parts:
        return sum(map(int, bedroom_parts[0].split(' + ')))
    else:
        single_bedroom = re.findall(r'\d+ bd', s)
        if single_bedroom:
            return int(single_bedroom[0].split()[0])
    return 0

# Function to extract bathrooms
def extract_bathrooms(s):
    bathrooms = re.findall(r'\d+ ba', s)
    if bathrooms:
        return int(bathrooms[0].split()[0])
    return 0

# Function to extract square footage
def extract_sqft(s):
    sqft = re.findall(r'\d+ - \d+ sf', s)
    if sqft:
        range_values = list(map(int, re.findall(r'\d+', sqft[0])))
        return sum(range_values) // len(range_values)
    sqft_single = re.findall(r'\d+ sf', s)
    if sqft_single:
        return int(re.findall(r'\d+', sqft_single[0])[0])
    
    return None

if __name__ == "__main__":
    main('Toronto')