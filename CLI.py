"""Command-line entry point for CAMS."""

import argparse
import os

from processing_functions import process_image, process_video


def parse_time_points(time_string):
    """Parse comma-separated timestamps such as ``0,15,30.5,67``."""
    try:
        time_points = [float(value.strip()) for value in time_string.split(",")]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Time points must be comma-separated numbers (for example: 0,15,30.5,67)"
        ) from exc

    if any(value < 0 for value in time_points):
        raise argparse.ArgumentTypeError("Time points cannot be negative.")
    return sorted(set(time_points))


def positive_float(value):
    """Parse a positive numeric command-line argument."""
    parsed = float(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("Value must be greater than zero.")
    return parsed


def main():
    parser = argparse.ArgumentParser(
        description="Analyze additive-manufacturing samples in an image or video."
    )
    parser.add_argument("input", help="Path to an input image or video file.")

    timing_group = parser.add_mutually_exclusive_group()
    timing_group.add_argument(
        "-i",
        "--interval",
        type=positive_float,
        help="For videos, analyze one frame every N seconds (default: 10).",
    )
    timing_group.add_argument(
        "-t",
        "--time-points",
        type=parse_time_points,
        help="For videos, analyze comma-separated timestamps such as 0,15,30.5,67.",
    )

    parser.add_argument(
        "-o", "--output", default="debug", help="Debug-image output directory."
    )
    parser.add_argument(
        "-m",
        "--min-area",
        type=positive_float,
        default=850,
        help="Minimum accepted contour area in pixels (default: 850).",
    )
    parser.add_argument(
        "-s",
        "--scale",
        type=positive_float,
        default=1,
        help="Calibration scale in pixels per inch (default: 1).",
    )
    parser.add_argument(
        "--csv",
        default="contour_stats.csv",
        help="Measurement CSV path (default: contour_stats.csv).",
    )
    parser.add_argument(
        "--exclude-edges",
        action="store_true",
        help="Exclude objects touching an image edge.",
    )
    parser.add_argument(
        "--dark-background",
        action="store_true",
        help="Use for light-colored samples on a dark background.",
    )

    args = parser.parse_args()
    extension = os.path.splitext(args.input)[1].lower()
    image_extensions = {".tif", ".tiff", ".jpg", ".jpeg", ".png", ".bmp"}
    common_arguments = {
        "output_path": args.output,
        "min_cont_area": args.min_area,
        "global_scale": args.scale,
        "csv_path": args.csv,
        "exclude_edges": args.exclude_edges,
        "dark_background": args.dark_background,
    }

    if extension in image_extensions:
        print("Image file detected.")
        process_image(image_path=args.input, **common_arguments)
    else:
        print("Video file detected.")
        process_video(
            video_path=args.input,
            interval_seconds=args.interval if args.interval is not None else 10.0,
            time_points=args.time_points,
            **common_arguments,
        )


if __name__ == "__main__":
    main()

