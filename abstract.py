import json
import os
import gzip


def read_data(folder: str, start: int = None, end: int = None):

    all_files = sorted(os.listdir(folder))

    files = all_files[start:end]

    for filename in files:

        full_path = os.path.join(folder, filename)

        try:
            if filename.endswith(".gz"):
                with gzip.open(full_path, "rt", encoding="utf-8") as file:
                    content = file.read()
                yield json.loads(content)

        except Exception as e:
            print(f"Error reading file {filename}: {e}")

def parser(data):
    result = {}
    base = data.get("data", {})
    result["restaurant_name"] = base.get("title")
    result["restaurant_id"] = base.get("uuid")
    result["city_slug"] = base.get("citySlug")

    location = base.get("location", {}) or {}

    result["Address"] = location.get("address")
    result["streetAddress"] = location.get("streetAddress")
    result["city"] = location.get("city")
    result["country"] = location.get("country")
    result["postalcode"] = location.get("postalCode")
    result["region"] = location.get("region")

    result["category"] = base.get("cuisineList")

    # timing
    day_time = []

    days_data = base.get("meta", {}).get("sectionHoursInfo", []) or []

    for day in days_data:

        day_range = day.get("dayRange")

        times = day.get("sectionHours", []) or []

        if not times:
            day_time.append({
                "days": day_range,
                "starttime": None,
                "endtime": None
            })
            continue

        for t in times:

            starttime = t.get("startTime")
            endtime = t.get("endTime")

            day_time.append({
                "days": day_range,
                "starttime": float(starttime / 60) if starttime else None,
                "endtime": float(endtime / 60) if endtime else None
            })

    result["Timing"] = day_time

    # menu
    category_list = []
    category_map = base.get("catalogSectionsMap", {}) or {}
    for section_key, sections in category_map.items():
        if not isinstance(sections, list):
            continue

        for section in sections:

            cat = {}
            cat_path = section.get('payload', {}).get('standardItemsPayload', {}).get('title', {})
            cat['category'] = cat_path.get('text')
            cat['items'] = []
            items_path = section.get('payload', {}).get('standardItemsPayload', {}).get('catalogItems', [])
            for item in items_path:

                items = {}

                items['id'] = item.get('uuid')
                items['title'] = item.get('title')
                items['item_description'] = item.get('itemDescription')

                items['price'] = item.get('priceTagline', {}).get('text')

                items['item_image'] = item.get('imageUrl')

                cat['items'].append(items)

            category_list.append(cat)

    result["Menu"] = category_list

    return result