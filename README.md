# ULO Scraper

A CLI application to scrape learning outcomes and assessment summaries from university websites.

## Installation

This project is designed for easy setup.

1.  **Run the setup script:**

    ```bash
    ./setup.sh
    ```

    This will create a local Python virtual environment in a `venv` directory and install all the necessary dependencies.

## Usage

The scraper is now a fully interactive, menu-driven application.

1.  **Launch the Application:**

    You can use the convenience script:
    ```bash
    ./run_scraper.sh
    ```
    Alternatively, after activating the virtual environment (`source venv/bin/activate`), you can run:
    ```bash
    python -m ulo_scraper
    ```

2.  **Navigate the Main Menu:**

    Once launched, you will see a banner and a main menu with the following options:
    *   **1. Start New Scrape:** Begin an interactive scraping session.
    *   **2. Help:** Display a help message.
    *   **3. Exit:** Close the application.

3.  **Start a Scrape:**

    *   Select option `1` from the main menu.
    *   The application will prompt you to enter the **Start URL** and the **CSS Selector** for the links to follow.
    *   For the University of Sydney handbook, you can use these details:
        *   **Start URL:** `https://www.sydney.edu.au/handbooks/law/undergraduate/compulsory-table.html`
        *   **CSS Selector:** `a[href*='/units/']`

4.  **View and Save Results:**

    *   After the scraping is complete, the results will be displayed in a formatted table directly in your terminal.
    *   You will then be prompted to save the results to a file. You can choose the filename and format (JSON, Markdown, or Text).

## Troubleshooting

### Scraper is Stuck on a Page

If the scraper appears to be stuck on a particular unit, you can press `Ctrl+C` to skip that unit and move on to the next one. The application will log a message indicating that the unit has been skipped and will continue the scraping process.
