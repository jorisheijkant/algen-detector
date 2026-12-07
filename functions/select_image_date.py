from datetime import date


def select_image_date(cloud_fractions: dict[date, float], target_date: date, max_cloud_fraction: float) -> date | None:
    clear_dates = [day for day, fraction in cloud_fractions.items() if fraction <= max_cloud_fraction]
    return min(clear_dates, key=lambda day: abs(day - target_date), default=None)
