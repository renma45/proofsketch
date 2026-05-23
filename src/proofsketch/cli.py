"""CLI for proofsketch."""

from __future__ import annotations

import sys

import click
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from proofsketch.core import sketch

console = Console()


@click.command()
@click.argument("claim", nargs=-1, required=True)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["markdown", "json", "rich"]),
    default="rich",
    show_default=True,
)
def main(claim: tuple[str, ...], fmt: str) -> None:
    """Sketch a structured proof outline for a mathematical claim.

    Example:

        proofsketch "the sum of two even integers is even"
    """
    text = " ".join(claim).strip()
    if not text:
        click.echo("error: empty claim", err=True)
        sys.exit(2)

    try:
        outline = sketch(text)
    except ValueError as exc:
        click.echo(f"error: {exc}", err=True)
        sys.exit(1)

    if fmt == "json":
        click.echo(outline.model_dump_json(indent=2))
        return
    if fmt == "markdown":
        click.echo(outline.to_markdown())
        return

    # rich (default)
    console.print(Panel.fit(outline.claim, title="Claim", border_style="cyan"))
    console.print(f"[bold]Strategy:[/] {outline.strategy.replace('_', ' ').title()}")
    console.print(f"[bold]Confidence:[/] {outline.confidence:.2f}")
    if outline.has_gaps():
        console.print("[yellow]⚠️  Outline contains open subgoals or unjustified steps.[/]")
    console.print(Markdown(outline.to_markdown()))
