from enum import IntEnum, StrEnum
from pathlib import Path

from fontTools.varLib.mutator import instantiateVariableFont, TTFont
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print
import typer


app = typer.Typer()


class FontStyle(StrEnum):
    REGULAR = "regular"
    ITALIC = "italic"


class FontWeight(IntEnum):
    THIN = 100
    EXTRA_LIGHT = 200
    LIGHT = 300
    NORMAL = 400
    MEDIUM = 500
    SEMI_BOLD = 600
    BOLD = 700
    EXTRA_BOLD = 800
    BLACK = 900

    @classmethod
    def from_weight(cls, weight: int):
        for fw in cls:
            if fw == weight:
                return fw

        raise ValueError("Invalid weight:", weight)


def get_output_file_name(input_file: Path, weight: int) -> str:
    font_name = input_file.name.rstrip(".ttf")
    weight_name = FontWeight.from_weight(weight).name.lower().replace("_", "-")
    return f"{font_name}-{weight_name}.ttf"


def instantiate_fonts(
    input_file: Path,
    output_dir: Path,
    weights: list[int],
):
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold cyan]{task.completed}/{task.total}[/]"),
        TextColumn("[bold blue]{task.description}"),
        transient=True,
    ) as progress:
        task = progress.add_task(f"Processing {input_file}", total=len(weights))
        for weight in weights:
            font = TTFont(input_file, recalcTimestamp=True)
            instantiateVariableFont(font, {"wght": weight}, inplace=True, overlap=True)
            output_name = get_output_file_name(input_file, weight)
            font.save(output_dir.joinpath(output_name))
            progress.update(task, advance=1)

    print(f"[bold green]Completed processing {input_file.name}[/bold green]")


@app.callback(invoke_without_command=True)
def callback(
    input_file: Path,
    output_dir: Path,
    weights: list[int] = [i * 100 for i in range(1, 10)],
):
    """
    Create static font files from the given variable font for each weight provided.

    Inputs:
        - input_file: Either a .ttf file, or a directory containing .ttf files
        - output_dir: Directory to save the generated static fonts to. NOTE: Keep it different than input directory.
        - weights: List of weights to generate fonts for.
    """
    if not output_dir.is_dir():
        print(f"Invalid output directory provided: {output_dir}")

    if input_file.is_dir():
        print(f"Processing all .ttf files in {input_file}")
        for i, file in enumerate(input_file.glob("*.ttf")):
            instantiate_fonts(file, output_dir, weights)

    elif input_file.is_file() and input_file.suffix == ".ttf":
        instantiate_fonts(input_file, output_dir, weights)

    else:
        print(f"Invalid input file provided: {input_file}")
        print("Must be a valid .ttf file, or a directory containing .ttf files")
        exit(1)
