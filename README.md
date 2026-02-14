# 🎮 Steam Wishlist Scraper

A robust and efficient Python tool designed to scrape any public Steam Wishlist and export the data to a clean CSV file. This project demonstrates advanced web scraping techniques, including handling of dynamic content, lazy-loading, and headless browser automation.

## ✨ Features

- **Dynamic Content Handling**: Uses Selenium to simulate scrolling and wait for content to trigger
- **Lazy-Loading Support**: Implements smart logic to skip empty/unrendered items and re-parse them after they load
- **Clean Data Extraction**: Collects Game Title, Price, Discount Percentage, Review Status, and Release Date
- **Headless Mode**: Runs in the background without opening a browser window (ideal for servers)
- **CLI Ready**: Easy-to-use command-line interface

## 🛠️ Tech Stack

- **Python 3.10+**
- **Selenium**: Browser automation
- **BeautifulSoup4**: Fast HTML parsing
- **Pandas**: Data manipulation and CSV export

## 🚀 Installation

1. **Clone the repository**:
```bash
   git clone https://github.com/your-username/steam-wishlist-scraper.git
   cd steam-wishlist-scraper
```

2. **Install dependencies**:
```bash
   pip install -r requirements.txt
```

3. **Requirements**:
   - Google Chrome installed
   - Chrome Driver (usually handled automatically by Selenium 4)

## 💻 Usage

Run the scraper from your terminal by providing a Steam ID (Vanity ID or ID64):
```bash
python main.py --id YOUR_STEAM_ID
```

**Note**: Ensure the Steam profile is set to Public for the scraper to access the wishlist.

## 📊 Output Format

The script generates a `.csv` file named `wishlist_ID_YYYY-MM-DD.csv` with the following columns:

- **Title**: Game name
- **Price**: Current price (or 'Free', 'Sign In')
- **Discount**: Discount percentage (if available)
- **Reviews**: Overall review sentiment
- **Date**: Game release date
- **Link**: Direct URL to the Steam Store page

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.