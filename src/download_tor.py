from . import download_tor_utils as torutils
from pathlib import Path
import multiprocessing

from dataclasses import dataclass

@dataclass
class DownloadTor:

    output_dir: Path

    def __post_init__(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def run(self, year, month, day):
        torutils.run(str(self.output_dir), year, month, day)

    def run_in_parallel(self):
        x_values=["2020", "2021", "2022", "2023"]
        processes = []
        for x in x_values:
            process = multiprocessing.Process(target=self.run, args=(x, 0, 0))
            processes.append(process)
            process.start()

        for process in processes:
            process.join()