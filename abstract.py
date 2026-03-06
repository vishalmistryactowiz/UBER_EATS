import json
import os
import gzip

def read_data(folder: str, start: int = None, end: int = None):
    all_files = os.listdir(folder)
    files = all_files[start:end]
    for filename in files:
        full_path = os.path.join(folder, filename)
        try:
            if filename.endswith(".gz"):
                with gzip.open(full_path, "rt", encoding="utf-8") as file:
                    content = file.read()
            yield json.loads(content)

        except json.JSONDecodeError as e:
            print(f"Skipping invalid JSON: {filename} | Error: {e}")


def parser(data):
    result = {}
    base = data.get("data", {})
    result["Name"] = base.get("title")
    result["U_id"] = base.get("uuid")
    result["city_slug"] = base.get("citySlug")
    location = base.get("location", {}) or {}
    result["Address"] = {
        "address": location.get("address"),
        "streetAddress": location.get("streetAddress"),
        "city": location.get("city"),
        "country":location.get("country"),
        "postalcode":location.get("postalCode"),
        "region": location.get("region"),
    }

    # categories and links
    result["category"] = base.get("cuisineList")
    link_list = []
    for link in base.get("categoryLinks", []) or []:
        li = link.get("link")
        if li:
            link_list.append(li)
    result["category_links"] = link_list

    # opening hours
    day_time = []
    days_data = base.get("meta", {}).get("sectionHoursInfo", []) or []
    for day in days_data:
        day_range = day.get("dayRange")
        tim = day.get("sectionHours", []) or []
        if not tim:
            day_time.append({"days": day_range, "starttime": None, "endtime": None})
            continue

        for i in tim:
            starttime = i.get("startTime")
            endtime   = i.get("endTime")
            day_time.append({
                "days":      day_range,
                "starttime": float(starttime / 60) if starttime is not None else None,
                "endtime":   float(endtime / 60)   if endtime   is not None else None,
            })

    result["Timing"] = day_time

    # menu categories and items
    catagory_list = []
    category_path = base.get("catalogSectionsMap", {}) or {}
    for  section_items in category_path.items():
        if not isinstance(section_items, list):
            continue
        for cat in section_items:
            payload  = cat.get("payload", {}) or {}
            category = payload.get("standardItemsPayload", {}) or {}

            title_obj = category.get("title", {}) or {}
            cat_name  = title_obj.get("text")
            if not cat_name:
                continue

            cat_dict = {"category": cat_name, "items": []}

            for item in category.get("catalogItems", []) or []:
                price_obj = item.get("priceTagline", {}) or {}
                cat_dict["items"].append({
                    "id":item.get("uuid"),
                    "title":item.get("title"),
                    "item_description": item.get("itemDescription"),
                    "price":price_obj.get("text"),
                    "item_image":item.get("imageUrl") or None,
                })

            catagory_list.append(cat_dict)

    result["Menu"] = catagory_list
    return result