
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.table import Table

from agent.assistant import (
    process_question,
    clear_conversation_history,
    clear_hardware_cache,
    HARDWARE_CACHES
)

console = Console()


def display_welcome():
    console.print(
        Panel(
            "[bold cyan]Linux Hardware Q&A Assistant[/bold cyan]\n\n"
            "Ask natural-language questions about your computer.\n\n"
            "[green]Supported hardware:[/green]\n"
            "- CPU and processor\n"
            "- RAM and memory\n"
            "- Storage devices\n"
            "- GPU and graphics\n"
            "- Motherboard and BIOS\n\n"
            "[dim]Type /help to view commands.[/dim]",
            title="Welcome",
            border_style="cyan"
        )
    )


def display_help():
    table = Table(title="Available Commands")
    table.add_column("Command", style="cyan")
    table.add_column("Description")

    table.add_row("/help", "Display available commands")
    table.add_row("/clear", "Clear conversation history")
    table.add_row("/cache", "Display hardware cache status")
    table.add_row("/refresh", "Clear hardware cache")
    table.add_row("/exit", "Exit the assistant")

    console.print(table)


def display_cache():
    table = Table(title="Hardware Cache Status")
    table.add_column("Hardware Tool", style="cyan")
    table.add_column("Cached", justify="center")

    for name, cache in HARDWARE_CACHES.items():
        status = (
            "[green]Yes[/green]"
            if cache.is_valid()
            else "[red]No[/red]"
        )
        table.add_row(name, status)

    console.print(table)


def main():
    display_welcome()

    while True:
        try:
            question = Prompt.ask(
                "\n[bold green]You[/bold green]"
            ).strip()

            if not question:
                continue

            command = question.lower()

            # Exit command.
            if command in ("/exit", "exit", "quit"):
                console.print("[yellow]Goodbye![/yellow]")
                break

            # Help command.
            elif command == "/help":
                display_help()
                continue

            # Clear conversation history.
            elif command == "/clear":
                clear_conversation_history()
                console.print(
                    "[green]Conversation history cleared.[/green]"
                )
                continue

            # Display cache status.
            elif command == "/cache":
                display_cache()
                continue

            # Refresh hardware cache.
            elif command == "/refresh":
                clear_hardware_cache()
                console.print(
                    "[green]Hardware cache cleared.[/green]"
                )
                continue

            # Reject unknown slash commands.
            elif command.startswith("/"):
                console.print(
                    "[yellow]Unknown command. "
                    "Type /help to see available commands.[/yellow]"
                )
                continue

            # Process normal hardware questions.
            with console.status(
                "[cyan]Analyzing your hardware...[/cyan]",
                spinner="dots"
            ):
                result = process_question(question)

            if result["status"] == "success":
                console.print(
                    Panel(
                        Markdown(result["answer"]),
                        title="Hardware Assistant",
                        border_style="green"
                    )
                )

                console.print(
                    f"[dim]Routing: {result['routing_method']} | "
                    f"Cache hits: {len(result['cache']['hits'])} | "
                    f"Cache misses: {len(result['cache']['misses'])}[/dim]"
                )

            elif result["status"] == "partial":
                console.print(
                    Panel(
                        result["message"] + "\n"
                        + str(result.get("details", "")),
                        title="Partial Result",
                        border_style="yellow"
                    )
                )

            else:
                console.print(
                    Panel(
                        result.get(
                            "message",
                            "Something went wrong."
                        ),
                        title="Assistant",
                        border_style="red"
                    )
                )

        except KeyboardInterrupt:
            console.print("\n[yellow]Goodbye![/yellow]")
            break

        except Exception as error:
            console.print(
                f"[red]Unexpected error: {error}[/red]"
            )


if __name__ == "__main__":
    main()
