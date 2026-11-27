"""Task 2: fetch student scores from an API, average them, draw a bar chart."""
import argparse
import sys

import matplotlib
matplotlib.use("Agg")  # save to a file; works without a display
import matplotlib.pyplot as plt
import requests

API_URL = "http://127.0.0.1:8000/scores"


def fetch_scores(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def clean_scores(records):
    """Keep only records with a name and a numeric score from 0 to 100."""
    valid = []
    for record in records:
        try:
            name = str(record["name"]).strip()
            score = float(record["score"])
        except (KeyError, TypeError, ValueError):
            continue
        if name and 0 <= score <= 100:
            valid.append((name, score))
    return valid


def average(scores):
    if not scores:
        raise ValueError("No valid scores to average")
    return sum(score for _, score in scores) / len(scores)


def make_chart(scores, avg, output):
    names = [name for name, _ in scores]
    values = [score for _, score in scores]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(names, values, color="steelblue")
    ax.bar_label(bars, fmt="%g")
    ax.axhline(avg, color="crimson", linestyle="--", label=f"Average: {avg:.2f}")
    ax.set_title("Student Test Scores")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 110)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=API_URL)
    parser.add_argument("--output", default="scores_chart.png")
    args = parser.parse_args()

    try:
        scores = clean_scores(fetch_scores(args.url))
        avg = average(scores)
    except (requests.RequestException, ValueError, TypeError) as error:
        sys.exit(f"Could not process scores: {error}")

    print(f"Students: {len(scores)}")
    print(f"Average score: {avg:.2f}")
    make_chart(scores, avg, args.output)
    print(f"Chart saved to {args.output}")


if __name__ == "__main__":
    main()
