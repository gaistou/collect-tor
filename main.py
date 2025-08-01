import src.download_tor as tor
from pathlib import Path
import click

@click.group()
def cli():
    pass

@cli.command('download', short_help="Télécharge les données Collector à une date donnée.")
@click.option('--output_dir', type=Path, required=True)
@click.option('--year', type=int, required=True)
@click.option('--month', type=int, required=True)
@click.option('--day', type=int, required=True)
def download(output_dir, year, month, day) -> None:
    tor.DownloadTor(output_dir).run(year, month, day)

@cli.command('download_all', short_help="Télécharge les données Collector de 2020, 2021, 2022 et 2023.")
@click.option('--output_dir', type=Path, required=True)
def download_all(output_dir) -> None:
    tor.DownloadTor(output_dir).run_in_parallel()

if __name__ == '__main__':
    cli()