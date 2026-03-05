import json

def read_data(file):
    with open(file ,"r") as f:
        data = json.load(f)
    return data

def parser(data):
    result={}
    base  = data.get("data",{})
    result["Name"] =base.get("title")
    result["U_id"] = base.get("uuid")
    result["city_slug"]=base.get("citySlug")
    result["Address"] = {
        "address" : base.get("location",{}).get("address"),
        "streetAddress" : base.get("location").get("streetAddress"),
        "city" : base.get("location").get("city"),
        'country' : base.get("location").get("country"),
        'postalcode' : base.get("location").get("postalCode"),
        'region' : base.get("location").get("region"),
    }

    # category list and link
    result["category"] = base.get("cuisineList")
    link_list=[]
    links = base.get("categoryLinks")
    for link in links:
        li = link.get("link")
        link_list.append(li)
    result["category_links"] = link_list

    #time and days
    day_time = []
    days = base.get("meta",{}).get("sectionHoursInfo",[])
    for day in days:
        days = day.get("dayRange")
        tim = day.get("sectionHours",[])
        if not tim:
            continue
        for i in tim:
            starttime =i.get("startTime")
            endtime =  i.get("endTime")
        ti_dict={
            "days" : days,
            "starttime":f"{float(starttime/60)}0",
            "endtime" :float(endtime/60),
        }
        day_time.append(ti_dict)
    result["Timing"] = day_time
    # category and items
    catagory_list =[]
    category_path = base.get("catalogSectionsMap", {})
    for cat in category_path.get('0ad5db85-c10f-5ad6-897c-f8ef6bd5cc78', []):
        category = cat.get('payload', {}).get('standardItemsPayload', {})
        catagorys = {}
        catagorys["category"] = category.get('title', {}).get('text', {})
        catagorys['items'] = []

        item_path = category.get('catalogItems', [])
        for item in item_path:
            items = {}
            items['id'] = item.get('uuid')
            items['title'] = item.get('title')
            items['item_description'] = item.get('itemDescription')
            items['price'] = item.get('priceTagline', {}).get('text')
            items['item_image'] = item.get('imageUrl') or None

            catagorys['items'].append(items)
        catagory_list.append(catagorys)   
    result["Menu"] = catagory_list

    return result

# def wr(data):
#     with open ("Jj.json","w") as f:
#         json.dump(data,f,indent=4)

