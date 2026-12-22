"""Image and video processing operations for CAMS."""

import datetime
import os

import cv2 as cv
import pandas as pd


def process_image(
    image_path,
    output_path,
    min_cont_area,
    global_scale,
    csv_path,
    exclude_edges,
    dark_background=False,
):
    """Load and analyze one image."""
    if not os.path.exists(image_path):
        print(f"Error: Image file not found at '{image_path}'")
        return

    frame = cv.imread(image_path)
    if frame is None:
        print(f"Error: Could not read image file at '{image_path}'")
        return

    print(f"Image loaded: {os.path.basename(image_path)}")
    print(f"Minimum contour area threshold: {min_cont_area} pixels")
    print(f"Measurement scale: {global_scale} pixels/inch")
    if exclude_edges:
        print("Excluding objects on edges.")
    if dark_background:
        print("Processing light objects on a dark background.")

    analyze_frame(
        frame=frame,
        output_directory=output_path,
        min_cont_area=min_cont_area,
        global_scale=global_scale,
        csv_path=csv_path,
        exclude_edges=exclude_edges,
        dark_background=dark_background,
    )
    print("Image processing complete.")


def process_video(
    video_path,
    interval_seconds,
    time_points,
    output_path,
    min_cont_area,
    global_scale,
    csv_path,
    exclude_edges,
    dark_background=False,
):
    """Analyze video frames at regular intervals or selected timestamps."""
    if not os.path.exists(video_path):
        print(f"Error: Video file not found at '{video_path}'")
        return

    capture = cv.VideoCapture(video_path)
    if not capture.isOpened():
        print(f"Error: Could not open video file at '{video_path}'")
        return

    fps = capture.get(cv.CAP_PROP_FPS)
    frame_count = int(capture.get(cv.CAP_PROP_FRAME_COUNT))
    if fps <= 0 or frame_count <= 0:
        print("Error: Could not retrieve valid FPS or frame count from the video.")
        capture.release()
        return

    total_seconds = frame_count / fps
    print(f"Video loaded: {os.path.basename(video_path)}")
    print(f"Total duration: {datetime.timedelta(seconds=round(total_seconds))}")
    print(f"FPS: {fps:.2f}")

    arguments = {
        "capture": capture,
        "fps": fps,
        "output_path": output_path,
        "min_cont_area": min_cont_area,
        "global_scale": global_scale,
        "csv_path": csv_path,
        "exclude_edges": exclude_edges,
        "dark_background": dark_background,
    }
    if time_points is not None:
        process_video_at_time_points(
            time_points=time_points, total_seconds=total_seconds, **arguments
        )
    else:
        process_video_at_intervals(
            interval_seconds=interval_seconds, **arguments
        )

    capture.release()
    print("Video processing complete.")


def process_video_at_time_points(
    capture,
    fps,
    time_points,
    total_seconds,
    output_path,
    min_cont_area,
    global_scale,
    csv_path,
    exclude_edges,
    dark_background=False,
):
    """Analyze video frames at selected timestamps."""
    valid_time_points = [value for value in time_points if value <= total_seconds]
    skipped = len(time_points) - len(valid_time_points)
    if skipped:
        print(f"Warning: {skipped} time point(s) exceed the video duration.")

    for frame_index, time_point in enumerate(valid_time_points):
        frame_number = int(time_point * fps)
        capture.set(cv.CAP_PROP_POS_FRAMES, frame_number)
        success, frame = capture.read()
        if not success:
            print(f"Warning: Could not read frame at {time_point:.1f}s")
            continue

        print(f"Processing {time_point:.1f}s (frame #{frame_number})...")
        analyze_frame(
            frame=frame,
            count=frame_index,
            output_directory=output_path,
            min_cont_area=min_cont_area,
            global_scale=global_scale,
            csv_path=csv_path,
            exclude_edges=exclude_edges,
            dark_background=dark_background,
        )


def process_video_at_intervals(
    capture,
    fps,
    interval_seconds,
    output_path,
    min_cont_area,
    global_scale,
    csv_path,
    exclude_edges,
    dark_background=False,
):
    """Analyze video frames at a fixed interval."""
    interval_frames = max(1, round(interval_seconds * fps))
    frame_iterator = 0
    interval_counter = 0

    while True:
        success, frame = capture.read()
        if not success:
            break

        if frame_iterator % interval_frames == 0:
            print(f"Processing interval {interval_counter} (frame #{frame_iterator})...")
            analyze_frame(
                frame=frame,
                count=interval_counter,
                output_directory=output_path,
                min_cont_area=min_cont_area,
                global_scale=global_scale,
                csv_path=csv_path,
                exclude_edges=exclude_edges,
                dark_background=dark_background,
            )
            interval_counter += 1
        frame_iterator += 1


def stats_to_csv(large_contours, frame_count, global_scale, output_csv_path):
    """Calculate contour measurements and append them to a CSV file."""
    rows = []
    area_conversion_factor = global_scale**2

    for contour_number, contour in enumerate(large_contours):
        area_in_sq_in = cv.contourArea(contour) / area_conversion_factor
        try:
            _, (width, height), _ = cv.fitEllipse(contour)
        except cv.error:
            _, (width, height), _ = cv.minAreaRect(contour)

        aspect_ratio = (
            max(width, height) / min(width, height)
            if width > 0 and height > 0
            else 1.0
        )
        rows.append(
            {
                "label": f"sample_{contour_number}_frame_{frame_count}",
                "area_sq_in": area_in_sq_in,
                "aspect_ratio": aspect_ratio,
            }
        )

    if not rows:
        print(f"No qualifying contours found in frame {frame_count}.")
        return

    csv_directory = os.path.dirname(output_csv_path)
    if csv_directory:
        os.makedirs(csv_directory, exist_ok=True)

    write_header = not os.path.exists(output_csv_path)
    try:
        pd.DataFrame(rows).to_csv(
            output_csv_path, mode="a", header=write_header, index=False
        )
        print(
            f"Appended {len(rows)} contours from frame {frame_count} "
            f"to {output_csv_path}"
        )
    except PermissionError:
        print(f"Error: Permission denied writing '{output_csv_path}'.")
        print("Make sure the CSV is not open in another program.")


def analyze_frame(
    frame,
    output_directory,
    min_cont_area,
    global_scale,
    csv_path,
    exclude_edges,
    dark_background=False,
    count=0,
):
    """Detect, measure, label, and export samples from one frame."""
    if frame is None:
        raise ValueError("Frame could not be read.")

    result = frame.copy()
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    blurred = cv.GaussianBlur(gray, (5, 5), 0)
    threshold_type = cv.THRESH_BINARY if dark_background else cv.THRESH_BINARY_INV
    _, thresholded = cv.threshold(
        blurred, 0, 255, threshold_type + cv.THRESH_OTSU
    )

    kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (5, 5))
    closed = cv.morphologyEx(thresholded, cv.MORPH_CLOSE, kernel)
    contours, _ = cv.findContours(closed, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE)

    if exclude_edges:
        height, width = closed.shape[:2]

        def touches_edge(contour):
            return any(
                x <= 0 or x >= width - 1 or y <= 0 or y >= height - 1
                for [[x, y]] in contour
            )

        original_count = len(contours)
        contours = [contour for contour in contours if not touches_edge(contour)]
        print(f"Filtered out {original_count - len(contours)} edge contour(s).")

    large_contours = [
        contour for contour in contours if cv.contourArea(contour) > min_cont_area
    ]
    stats_to_csv(large_contours, count, global_scale, csv_path)

    cv.drawContours(result, large_contours, -1, (255, 0, 0), 2)
    for index, contour in enumerate(large_contours):
        moments = cv.moments(contour)
        if moments["m00"]:
            center_x = int(moments["m10"] / moments["m00"])
            center_y = int(moments["m01"] / moments["m00"])
        else:
            center_x, center_y, _, _ = cv.boundingRect(contour)

        cv.putText(
            result,
            str(index),
            (center_x, center_y),
            cv.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )

    os.makedirs(output_directory, exist_ok=True)
    debug_images = {
        f"grayscale_debug_{count}.jpg": gray,
        f"blurred_debug_{count}.jpg": blurred,
        f"thresholded_debug_{count}.jpg": thresholded,
        f"closed_debug_{count}.jpg": closed,
        f"final_contour_{count}.jpg": result,
    }
    for filename, image in debug_images.items():
        cv.imwrite(os.path.join(output_directory, filename), image)


# Backward-compatible name used in the published source listing.
stats_to_CSV = stats_to_csv

