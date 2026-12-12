
import json
import logging
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup


BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "config.json", "r", encoding="utf-8") as file:
    CONFIG = json.load(file)

logging.basicConfig(
    filename=BASE_DIR / CONFIG["log_file"],
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def scrape_hospital_tables(url=None):
    """Extract structural tables from a public webpage."""

    target_url = url or CONFIG["target_url"]

    if not isinstance(target_url, str) or not target_url.startswith(("http://", "https://")):
        raise ValueError("A valid HTTP or HTTPS URL is required.")

    try:
        response = requests.get(
            target_url,
            timeout=CONFIG["request_timeout"],
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        tables = soup.find_all("table")

        if not tables:
            raise ValueError("No HTML tables found on the webpage.")

        extracted_tables = []

        for index, table in enumerate(tables, start=1):
            try:
                dataframes = pd.read_html(str(table))

                if dataframes:
                    dataframe = dataframes[0]

                    if not dataframe.empty:
                        dataframe["Source_Table"] = index
                        extracted_tables.append(dataframe)

            except (ValueError, ImportError) as error:
                logging.error("Could not parse table %s: %s", index, error)

        if not extracted_tables:
            raise ValueError("No readable tables could be extracted.")

        result = pd.concat(extracted_tables, ignore_index=True)
        return result

    except requests.RequestException as error:
        logging.exception("Website request failed.")
        raise RuntimeError(f"Website request failed: {error}") from error


def save_results(dataframe):
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    if dataframe.empty:
        raise ValueError("Cannot save an empty dataset.")

    output_path = BASE_DIR / CONFIG["output_file"]
    dataframe.to_csv(output_path, index=False)
    return output_path


def benchmark_scraping():
    """Measure scraping time over configured runs."""

    runs = CONFIG["benchmark_runs"]

    if not isinstance(runs, int) or runs <= 0:
        raise ValueError("benchmark_runs must be a positive integer.")

    durations = []

    for _ in range(runs):
        start_time = time.perf_counter()
        scrape_hospital_tables()
        durations.append(time.perf_counter() - start_time)

    return {
        "runs": runs,
        "average_seconds": sum(durations) / len(durations),
        "minimum_seconds": min(durations),
        "maximum_seconds": max(durations)
    }


def main():
    print("Hospital Web Sourcing started.")

    try:
        start_time = time.perf_counter()

        data = scrape_hospital_tables()
        output_path = save_results(data)

        total_time = time.perf_counter() - start_time

        print("\nWEB SCRAPING RESULTS")
        print("--------------------")
        print(f"Tables and rows extracted: {len(data)}")
        print(f"Columns found: {len(data.columns)}")
        print(f"Saved file: {output_path.name}")
        print(f"Execution time: {total_time:.4f} seconds")

        print("\nPerformance Benchmark")
        benchmark = benchmark_scraping()

        print(f"Benchmark runs: {benchmark['runs']}")
        print(f"Average time: {benchmark['average_seconds']:.4f} seconds")
        print(f"Minimum time: {benchmark['minimum_seconds']:.4f} seconds")
        print(f"Maximum time: {benchmark['maximum_seconds']:.4f} seconds")

        print("\nHospital Web Sourcing completed successfully!")

    except Exception as error:
        logging.exception("Project execution failed.")
        print(f"Error: {error}")
        print("Check scraping_errors.log for details.")


if __name__ == "__main__":
    main()
