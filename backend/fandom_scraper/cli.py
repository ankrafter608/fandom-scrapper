import asyncio
import json
import os
from typing import List, Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich import print as rprint
from .core import FandomScraper
from .models import WikiPage

app = typer.Typer(help="The Perfect Fandom Scraper")
console = Console()

async def scrape_multiple(scraper: FandomScraper, titles: List[str], output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    results = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Scraping pages...", total=len(titles))
        
        # Limit concurrency to be polite
        sem = asyncio.Semaphore(5)
        
        async def fetch_and_save(title: str):
            async with sem:
                page = await scraper.get_page_info(title)
                if page:
                    filename = "".join(x for x in title if x.isalnum() or x in " -_").strip()
                    path = os.path.join(output_dir, f"{filename}.json")
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(page.model_dump(), f, indent=4, ensure_ascii=False)
                    results.append(page)
                progress.update(task, advance=1)

        await asyncio.gather(*(fetch_and_save(t) for t in titles))
    
    return results

@app.command()
def page(
    wiki: str = typer.Argument(..., help="Wiki name (e.g. 'minecraft')"),
    title: str = typer.Argument(..., help="Page title"),
    output: str = typer.Option("output", help="Output directory"),
    images: bool = typer.Option(False, "--images", "-i", help="Download images"),
    format: str = typer.Option("json", "--format", "-f", help="Output format: json, md"),
):
    """Scrape a single page and save it."""
    async def run():
        scraper = FandomScraper(wiki)
        page = await scraper.get_page_info(title)
        if page:
            rprint(f"[bold green]Successfully scraped:[/bold green] {page.title}")
            
            # Show Infobox in a Table
            if page.infobox:
                table = Table(title=f"Infobox: {page.title}")
                table.add_column("Key", style="cyan")
                table.add_column("Value", style="magenta")
                for k, v in page.infobox.items():
                    table.add_row(k, v)
                console.print(table)
            
            os.makedirs(output, exist_ok=True)
            filename = "".join(x for x in title if x.isalnum() or x in " -_").strip()
            
            if format == "json":
                path = os.path.join(output, f"{filename}.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(page.model_dump(), f, indent=4, ensure_ascii=False)
            elif format == "md":
                path = os.path.join(output, f"{filename}.md")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(f"# {page.title}\n\n")
                    f.write(f"**URL:** {page.url}\n\n")
                    if page.infobox:
                        f.write("## Infobox\n")
                        for k, v in page.infobox.items():
                            f.write(f"- **{k}**: {v}\n")
                        f.write("\n")
                    f.write(page.content_markdown or page.content_text)
            
            rprint(f"[dim]Saved to {path}[/dim]")

            if images and page.images:
                img_dir = os.path.join(output, "images")
                with Progress(console=console) as progress:
                    task = progress.add_task("[cyan]Downloading images...", total=len(page.images))
                    for img in page.images[:10]: # Limit to 10 for safety
                        await scraper.download_image(img, img_dir)
                        progress.update(task, advance=1)
        else:
            rprint("[bold red]Failed to fetch page.[/bold red]")
        await scraper.close()

    asyncio.run(run())

@app.command()
def category(
    wiki: str = typer.Argument(..., help="Wiki name"),
    cat: str = typer.Argument(..., help="Category name"),
    limit: Optional[int] = typer.Option(None, help="Limit number of pages"),
    output: str = typer.Option("output", help="Output directory"),
):
    """Scrape all pages in a category."""
    async def run():
        scraper = FandomScraper(wiki)
        console.print(f"[yellow]Fetching pages in category: {cat}...[/yellow]")
        titles = await scraper.get_category_pages(cat)
        
        if limit:
            titles = titles[:limit]
            
        if not titles:
            rprint("[red]No pages found in this category.[/red]")
            return

        rprint(f"[blue]Found {len(titles)} pages.[/blue]")
        await scrape_multiple(scraper, titles, output)
        await scraper.close()
        rprint("[bold green]Batch scraping complete![/bold green]")

    asyncio.run(run())

@app.command()
def dump(
    wiki: str = typer.Argument(..., help="Wiki name"),
    limit: Optional[int] = typer.Option(None, help="Limit number of pages"),
    output: str = typer.Option("dumps", help="Output directory"),
):
    """Scrape EVERYTHING from a wiki."""
    async def run():
        scraper = FandomScraper(wiki)
        console.print(f"[bold yellow]Discovering all pages on {wiki}.fandom.com...[/bold yellow]")
        titles = await scraper.get_all_page_titles()
        
        if limit:
            titles = titles[:limit]
            
        if not titles:
            rprint("[red]No pages found.[/red]")
            return

        rprint(f"[blue]Found {len(titles)} total articles.[/blue]")
        await scrape_multiple(scraper, titles, os.path.join(output, wiki))
        await scraper.close()
        rprint(f"[bold green]Full dump of {wiki} complete![/bold green]")

    asyncio.run(run())

if __name__ == "__main__":
    app()
