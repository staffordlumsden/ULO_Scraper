"""Main CLI entry point for the ULO Scraper."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.align import Align
from rich.table import Table
from rich.text import Text
from rich.rule import Rule
import pyfiglet
from datetime import datetime

from . import scraper
from . import formatter

app = typer.Typer()
console = Console()

def print_banner():
    """Prints the application banner."""
    banner_text = pyfiglet.figlet_format("ULO Scraper", font="standard")
    console.print(Align.center(f"[bold green]{banner_text}[/bold green]"))
    
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    info_text = Text(justify="center")
    info_text.append("Version: 0.2 | ")
    info_text.append(f"Date: {date_str}\n")
    info_text.append("Copyright (c) 2025 Stafford Lumsden")
    
    console.print(Align.center(info_text))
    
    explanation = "This tool automatically scrapes a website to capture and record specific information, such as university learning outcomes."
    console.print(Panel(Align.center(explanation), title="[bold]About[/bold]", border_style="blue", expand=False))
    console.print()

def print_help():
    """Prints the help message."""
    table = Table.grid(expand=True, padding=(0, 2))
    table.add_column(width=25)
    table.add_column()

    table.add_row(Text("Main Menu", style="bold green"), "")
    table.add_row("1. Start New Scrape", "Begin an interactive scraping session.")
    table.add_row("2. Help", "Display this help message.")
    table.add_row("3. Exit", "Exit the application.")
    table.add_row("", "")
    table.add_row(Text("In-Scrape Commands", style="bold yellow"), "")
    table.add_row("Ctrl+C", "Skip the current unit if it is stuck.")
    
    console.print(Panel(table, title="[bold]Help Menu[/bold]", border_style="white", expand=True))

def run_scrape_interactive():
    """Handles the interactive scraping session."""
    console.print(Rule("[bold cyan]Starting New Scrape[/bold cyan]"))
    start_url = Prompt.ask("[bold]Please enter the starting URL[/bold]")
    link_selector = Prompt.ask("[bold]Please enter the CSS selector for the links to follow[/bold]", default="a[href*='/units/']")
    level = Prompt.ask("Select unit level to scrape", choices=["All","1000","2000","3000","4000","5000","6000"], default="All")

    console.print(f"\nStarting crawl at: [bold green]{start_url}[/bold green] for [bold cyan]{level}-level[/bold cyan] units.")
    console.print("[italic yellow]Press Ctrl+C to skip a unit that appears to be stuck.[/italic yellow]")

    try:
        # Spinner ONLY around the scrape
        with console.status("[bold yellow]Scraping in progress...[/bold yellow]") as status:
            results = scraper.scrape_site(start_url, link_selector, level, status)

        # We are OUTSIDE the status now: safe to print and prompt
        if not results:
            console.print("[bold red]No data found. Please check your selectors and the website structure.[/bold red]")
            return

        console.print(f"\n[bold green]Scraping complete! Found {len(results)} items.[/bold green]")

        table = Table(title="Scraped Results", show_header=True, header_style="bold magenta", expand=True)
        table.add_column("Unit", max_width=35)
        table.add_column("Outline Year", width=15)
        table.add_column("Learning Outcomes", ratio=2)
        table.add_column("Assessment Summary", ratio=3)
        for item in results:
            table.add_row(
                item.get("title"),
                item.get("outline_year", "N/A"),
                item.get("learning_outcomes", "N/A"),
                item.get("assessment_summary", "N/A"),
            )
        console.print(table)

        # Prompts are safe here
        save_choice = Prompt.ask("\n[bold]Save results to a file?[/bold]", choices=["yes", "no"], default="yes")
        if save_choice == "yes":
            output_file = Prompt.ask("Enter the base name for the output file", default="output")
            format_choice = Prompt.ask("Choose format", choices=["json", "md", "txt", "csv"], default="md")

            output_content = formatter.format_output(results, formatter.OutputFormat(format_choice))
            file_name = f"{output_file}.{format_choice}"
            with open(file_name, "w", encoding="utf-8") as f:
                f.write(output_content)
            console.print(f"\n[bold green]Saved to [underline]{file_name}[/underline][/bold green]")

    except Exception as e:
        console.print(f"\n[bold red]An error occurred: {repr(e)}[/bold red]")

@app.command(name="start", help="Starts the interactive ULO Scraper application.")
def main_loop():
    """The main application loop."""
    print_banner()
    while True:
        try:
            console.print(Rule("[bold blue]Main Menu[/bold blue]"))
            menu_text = Text(justify="center")
            menu_text.append("1. Start New Scrape\n")
            menu_text.append("2. Help\n")
            menu_text.append("3. Exit")
            console.print(Align.center(menu_text))
            
            choice = Prompt.ask("[bold]Select an option[/bold]", choices=["1", "2", "3"], default="1")

            if choice == "1":
                run_scrape_interactive()
            elif choice == "2":
                print_help()
            elif choice == "3":
                break
            
            Prompt.ask("\nPress Enter to return to the main menu.")
            console.clear()
            print_banner()
        except KeyboardInterrupt:
            break # Exit gracefully on Ctrl+C from main menu
    
    console.print("\n[bold]Exiting. Goodbye![/bold]")

if __name__ == "__main__":
    import sys
    if len(sys.argv) == 1:
        sys.argv.append('start')
    app()
