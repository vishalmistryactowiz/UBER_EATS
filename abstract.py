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
    result["restaurant_name"] = base.get("title")
    result["restaurant_id"] = base.get("uuid")
    result["city_slug"] = base.get("citySlug")
    location = base.get("location", {}) or {}
    result["Address"] =location.get("address")
    result["streetAddress"]= location.get("streetAddress")
    result["city"]= location.get("city")
    result["country"]=location.get("country")
    result["postalcode"]= location.get("postalCode")
    result["region"]= location.get("region")
    
    # categories and links
    result["category"] = base.get("cuisineList")
    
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
    for section_key, section_items in category_path.items():        # ← loop all keys
        if not isinstance(section_items, list):
            continue
        for section_items in section_items:
            cat_path = section_items.get('payload', {}).get('standardItemsPayload', {}).get('title', {})
            cat_dict = {}
            cat_dict['category'] = cat_path.get('text', {})
            cat_dict['items'] = []

            itme_path = section_items.get('payload', {}).get('standardItemsPayload', {}).get('catalogItems', [])
            for item in itme_path:
                items = {}
                items['id'] = item.get('uuid', {})
                items['title'] = item.get('title', {})
                items['item_description'] = item.get('itemDescription', {})
                items['price']= item.get('priceTagline', {}).get('text', {})
                items['item_image']= item.get('imageUrl', {}) or None
                cat_dict['items'].append(items)
            catagory_list.append(cat_dict)
    result["Menu"] = json.dumps(catagory_list)
    return result
