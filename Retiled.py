import os
import re
import hashlib
import requests
from flask import Flask, Response, send_from_directory, jsonify, abort, request, Response, url_for, make_response, send_file, redirect
from html import escape
from urllib.parse import urlparse, parse_qs, unquote, quote, urlencode 
from datetime import datetime, timezone, timedelta
from deep_translator import GoogleTranslator
from email.utils import parsedate_to_datetime
from bs4 import BeautifulSoup
from xml.sax.saxutils import escape
from werkzeug.datastructures import Headers 
import matplotlib
matplotlib.use('Agg')  # Use the non-GUI backend before importing pyplot
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from collections import OrderedDict
from email.utils import format_datetime, parsedate_to_datetime
import threading
import locale
import json
import time 
import html 
import pandas as pd
import uuid
import urllib.parse
import random
import traceback
import feedparser
from xml.etree.ElementTree import Element, SubElement, tostring
import xml.etree.ElementTree as ET
import math
 
 

app = Flask(__name__)
 

# Disable warnings for self-signed certs (MSN uses broken chain on some subdomains)
requests.packages.urllib3.disable_warnings()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

 

JSON_FOLDER = "market_json"  # Replace this
 
IMAGE_FOLDER = os.path.join("static", "bing_images")
API_KEY = 'j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo'
OCID = 'msftweather'
ICON_DIR = "static/weather/55x45"
OVERVIEW_JSON_PATH = "overview.json"
TRAVEL_INTERESTS_FILE = "travelinterestids.txt"
def fetch_articles(lang_code="en-us"):
    lang_code = (lang_code or "en-us").lower()

    feed_url = (
        "https://api.msn.com:443/news/feed/pages/channelfeed?"
        "activityId=38A085DC-3C51-41B7-A36F-19030D0F56A8"
        "&timeOut=10000"
        "&scn=ANON"
        "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
        f"&cm={lang_code}"
        "&User=m-00F1EE5495926F9315A5F85194C56EAA"
        "&newsSkip=24"
        "&$skip=1"
    )

    fallback_img = "http://i0.wp.com/techsummit.tech/wp-content/uploads/2024/07/DpiAwkGX4AA34TQ.jpg"
    fallback = {
        "text1": "Whoops! MSN feed not available",
        "text2": "Failed to fetch feed or unsupported response",
        "text3": ":(",
        "text4": "Please check the feed URL or API key",
        "text5": "No articles found",
        "text6": "",
        "text7": "",
        "img_url": fallback_img,
        "img_url2": fallback_img,
        "img_url3": fallback_img,
        "nextPageUrl": None
    }

    try:
        r = requests.get(feed_url, timeout=10, verify=False)
        r.raise_for_status()
        data = r.json()

        # If the result is a list (bad format), return fallback immediately
        if not isinstance(data, dict):
            print("❌ Received list instead of dict from feed.")
            return fallback

        sections = data.get("sections", [])
        if not sections or not isinstance(sections, list):
            print("❌ 'sections' missing or invalid")
            return fallback

        cards = sections[0].get("cards", [])
        if not cards or not isinstance(cards, list):
            print("❌ 'cards' missing or invalid")
            return fallback

        # Extract up to 7 titles
        texts = [card.get("title", "Sem título") for card in cards[:7]]
        while len(texts) < 7:
            texts.append("")

        # Extract up to 5 images
        image_urls = []
        for card in cards:
            images = card.get("images", [])
            if isinstance(images, list) and images:
                url = images[0].get("url")
                if url:
                    image_urls.append(url)
        while len(image_urls) < 5:
            image_urls.append(fallback_img)

        result = {
            f"text{i+1}": escape(texts[i]) for i in range(7)
        }
        result.update({
            "img_url": escape(image_urls[0]),
            "img_url2": escape(image_urls[1]),
            "img_url3": escape(image_urls[4]),
            "nextPageUrl": data.get("nextPageUrl", None)
        })

        return result

    except Exception as e:
        print(f"❌ Error fetching articles: {e}")
        return fallback
 
@app.route("/cgtile/v1/<lang>/News/Today.xml")
def tile_today(lang):
    c = fetch_articles(lang_code=lang.lower())
    c["lang_code"] = lang.lower()
    xml = """<tile>
<visual version="2" lang="{lang_code}">
  <binding template="TileSquare150x150PeekImageAndText04">
    <image id="1" src="{img_url}" alt=""/>
    <text id="1">{text1}</text>
  </binding>
  <binding template="TileWide310x150ImageAndText01">
    <image id="1" src="{img_url}" alt=""/>
    <text id="1">{text1}</text>
  </binding>
  <binding template="TileSquare310x310ImageAndText01">
    <image id="1" src="{img_url}" alt=""/>
    <text id="1">{text1}</text>
  </binding>
</visual>
</tile>""".format(**c)
    return Response(xml, mimetype='application/xml')


@app.route("/cgtile/v1/<lang>/News/today/2.xml")
def tile_today_2(lang):
    c = fetch_articles(lang_code=lang.lower())
    c["lang_code"] = lang.lower()
    xml = """<tile>
<visual version="2" lang="{lang_code}">
  <binding template="TileSquare150x150Text04" branding="name">
    <text id="1">{text2}</text>
  </binding>
  <binding template="TileWide310x150Text04" branding="name">
    <text id="1">{text2}</text>
  </binding>
  <binding template="TileSquare310x310TextList02" branding="name">
    <text id="1">{text2}</text>
    <text id="2">{text3}</text>
    <text id="3">{text4}</text>
  </binding>
</visual>
</tile>""".format(**c)
    return Response(xml, mimetype='application/xml')


@app.route("/cgtile/v1/<lang>/News/today/3.xml")
def tile_today_3(lang):
    c = fetch_articles(lang_code=lang.lower())
    c["lang_code"] = lang.lower()
    xml = """<tile>
<visual version="2" lang="{lang_code}">
  <binding template="TileSquare150x150Text04" branding="name">
    <text id="1">{text3}</text>
  </binding>
  <binding template="TileWide310x150Text04" branding="name">
    <text id="1">{text3}</text>
  </binding>
  <binding template="TileSquare310x310TextList02" branding="name">
    <text id="1">{text3}</text>
    <text id="2">{text4}</text>
    <text id="3">{text5}</text>
  </binding>
</visual>
</tile>""".format(**c)
    return Response(xml, mimetype='application/xml')


@app.route("/cgtile/v1/<lang>/News/today/4.xml")
def tile_today_4(lang):
    c = fetch_articles(lang_code=lang.lower())
    c["lang_code"] = lang.lower()
    xml = """<tile>
<visual version="2" lang="{lang_code}">
  <binding template="TileSquare150x150Text04" branding="name">
    <text id="1">{text5}</text>
  </binding>
  <binding template="TileWide310x150SmallImageAndText03" branding="name">
    <image id="1" src="{img_url3}" alt=""/>
    <text id="1">{text5}</text>
  </binding>
  <binding template="TileSquare310x310TextList02" branding="name">
    <text id="1">{text5}</text>
    <text id="2">{text6}</text>
    <text id="3">{text7}</text>
  </binding>
</visual>
</tile>""".format(**c)
    return Response(xml, mimetype='application/xml')


 # Load interest ids map on startup for efficiency
interest_map = {}
with open('travelinterestids.txt', 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if not line or ',' not in line:
            continue
        lang_code, interest_id = line.split(',', 1)
        interest_map[lang_code.lower()] = interest_id.strip()


def get_current_dotnet_ticks():
    # Helper to generate .NET ticks for current time if missing in data
    # .NET ticks = 100-nanosecond intervals since 1/1/0001
    epoch = datetime(1, 1, 1)
    now = datetime.utcnow()
    ticks = int((now - epoch).total_seconds() * 10_000_000)
    return ticks

@app.route('/cg/v7/<lang>/Travel/home2.js')
def travel_home2(lang):
    lang = lang.lower()

    interest_id = interest_map.get(lang)
    if not interest_id:
        return abort(404, description="Interest ID not found for language")

    base_url = "https://assets.msn.com/service/MSN/Feed"
    params = {
        '$top': '30',
        'DisableTypeSerialization': 'true',
        'activityId': '55D16284-A9B1-4DD1-953E-2E6982D94889',
        'apikey': '8RwD77wJgNQmmVBdGmZsK6vvPCrG58iRCQRoPsE4JJ',
        'cipenabled': 'false',
        'cm': lang,
        'contentType': 'slideshow',
        'ids': interest_id,
        'infopaneCount': '10',
        'it': 'web',
        'ocid': 'travel-verthp-feeds',
        'queryType': 'myfeed',
        'responseSchema': 'cardview',
        'scn': 'ANON',
        'timeOut': '1000',
        'user': 'm-31438E9A21C9613A37BC9B2C209E6070',
        'wrapodata': 'false'
    }

    try:
        r = requests.get(base_url, params=params, timeout=5, verify=False)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        return abort(502, description=f"Error fetching MSN feed: {e}")

    # Parse cards from "subCards" top-level array
    cards = data.get('subCards', [])

    entities = []
    for card in cards:
        if card.get('type') != 'slideshow':
            # skip non-slideshow cards
            continue

        abstract = card.get('abstract', '')
        headline = card.get('title', '')
        pubdate = card.get('publishedDateTime')
        if pubdate:
            # Convert ISO 8601 datetime to .NET ticks if needed, else keep as-is
            try:
                dt = datetime.datetime.fromisoformat(pubdate.replace("Z", "+00:00"))
                # Convert to .NET ticks:
                epoch = datetime.datetime(1, 1, 1, tzinfo=datetime.timezone.utc)
                delta = dt - epoch
                pubdate_ticks = int(delta.total_seconds() * 10_000_000)
            except Exception:
                pubdate_ticks = get_current_dotnet_ticks()
        else:
            pubdate_ticks = get_current_dotnet_ticks()

        # Extract image from first slide if exists
        img_url = ""
        alt_text = ""
        attribution = ""
        caption = ""
        images_list = []

        slides = card.get('slides', [])
        if slides:
            first_slide = slides[0]
            img = first_slide.get('image', {})
            img_url = img.get('url', '')
            alt_text = img.get('title', '') or card.get('title', '')
            attribution = img.get('attribution', '')
            caption = img.get('caption', '')

            # Compose images array with original and lowRes
            images_list = [
                {
                    "height": img.get('height', 1200),
                    "name": "original",
                    "url": img_url,
                    "width": img.get('width', 1860)
                },
                {
                    "height": int(img.get('height', 1200) / 5),
                    "name": "lowRes",
                    "url": img_url,
                    "width": int(img.get('width', 1860) / 5)
                }
            ]
        else:
            # fallback: check card-level images array
            imgs = card.get('images', [])
            if imgs:
                first_img = imgs[0]
                img_url = first_img.get('url', '')
                alt_text = first_img.get('title', '') or card.get('title', '')
                attribution = first_img.get('attribution', '')
                caption = first_img.get('caption', '')
                images_list = [
                    {
                        "height": first_img.get('height', 1200),
                        "name": "original",
                        "url": img_url,
                        "width": first_img.get('width', 1860)
                    },
                    {
                        "height": int(first_img.get('height', 1200) / 5),
                        "name": "lowRes",
                        "url": img_url,
                        "width": int(first_img.get('width', 1860) / 5)
                    }
                ]

        entity = {
            "content": {
                "abstract": abstract,
                "headline": headline,
                "publicationDate": {
                    "published": {
                        "utctime": pubdate_ticks
                    }
                },
                "source": {}
            },
            "destination": f"entitytype=slideshow&pageId={interest_id}",
            "image": {
                "altText": alt_text,
                "attribution": attribution,
                "caption": caption,
                "images": images_list
            },
            "templateClass": "S"
        }
        entities.append(entity)

    # Use data lastModified if available
    last_modified_ticks = data.get('lastModified', {}).get('utctime')
    if not last_modified_ticks:
        last_modified_ticks = get_current_dotnet_ticks()

    result = {
        "clusters": [
            {
                "entityList": {
                    "categoryName": "HomeHero",
                    "collectionId": "HomeHero",
                    "entities": entities
                },
                "lastModified": {
                    "utctime": last_modified_ticks
                },
                "type": "EntityList"
            }
        ],
        "lastModified": {
            "utctime": last_modified_ticks
        },
        "version": 1
    }

    return jsonify(result)


@app.route('/ssd/v1/<lang>/travel/null.js')
def msn_travel_slideshow(lang):
    interest_id = interest_map.get(lang.lower())
    if not interest_id:
        return abort(404, description="Interest ID not found for language")

    base_url = "https://assets.msn.com/service/MSN/Feed"
    params = {
        '$top': '30',
        'DisableTypeSerialization': 'true',
        'activityId': '55D16284-A9B1-4DD1-953E-2E6982D94889',
        'apikey': '8RwD77wJgNQmmVBdGmZsK6vvPCrG58iRCQRoPsE4JJ',
        'cipenabled': 'false',
        'cm': lang,
        'contentType': 'slideshow',
        'ids': interest_id,
        'infopaneCount': '10',
        'it': 'web',
        'ocid': 'travel-verthp-feeds',
        'queryType': 'myfeed',
        'responseSchema': 'cardview',
        'scn': 'ANON',
        'timeOut': '1000',
        'user': 'm-31438E9A21C9613A37BC9B2C209E6070',
        'wrapodata': 'false'
    }

    try:
        r = requests.get(base_url, params=params, timeout=5, verify=False)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        return abort(502, description=f"Error fetching MSN feed: {e}")

    cards = data.get("subCards", [])

    for card in cards:
        if card.get("type") != "slideshow":
            continue

        title = card.get("title", "") or ""
        desc = card.get("abstract", "") or ""
        byline = card.get("byline") or card.get("title", "") or ""

        slides_raw = card.get("slides", [])
        slides = []

        for i, slide in enumerate(slides_raw):
            image_data = slide.get("image", {})
            image_url = image_data.get("url")
            if not image_url:
                continue

            slides.append({
                "title": slide.get("title", f"Slide {i+1}"),
                "desc": slide.get("caption", "") or "",
                "uniqueIdentifier": f"{card.get('id', 'slide')}_{i}",
                "attribution": image_data.get("attribution", "") or " ",
                "altText": image_data.get("title", "") or " ",
                "image": {
                    "height": 1200,
                    "url": image_url,
                    "width": 1860
                },
                "thumbnail": {
                    "height": 103,
                    "url": image_url,
                    "width": 160
                }
            })

        response = {
            "byline": byline,
            "desc": desc,
            "slides": slides,
            "title": title,
            "version": 1
        }

        return jsonify(response)

    return abort(404, description="No slideshow found in feed.")


 

def filetime_next_10_days():
    """Simula timestamps FILETIME para os próximos 10 dias."""
    EPOCH_AS_FILETIME = 116444736000000000
    HUNDREDS_OF_NS = 10000000
    result = []
    base = datetime.utcnow()
    for i in range(10):
        future = base.replace(hour=12)  # manter meio-dia como referência
        ft = EPOCH_AS_FILETIME + int(future.timestamp()) * HUNDREDS_OF_NS
        result.append(str(ft))
        base += timedelta(days=1)  # ✅ data segura
    return result


icon_map = {
    "1": "31", "2": "31", "3": "26", "4": "26", "5": "29", "6": "26", "7": "27",
    "8": "19", "9": "20b", "10": "40", "11": "5b", "12": "11b", "13": "1", "14": "1b",
    "15": "1", "16": "40", "17": "20", "18": "20b", "19": "20c", "20": "5", "21": "7",
    "22": "5b", "23": "20b", "24": "19b", "25": "19c", "26": "31", "27": "17", "28": "31b",
    "29": "31b", "30": "27b", "31": "29b", "32": "23", "33": "34_33", "34": "34_33",
    "35": "25b", "36": "40", "37": "1", "38": "1b", "39": "12", "40": "12b", "41": "43",
    "42": "44", "43": "43", "44": "44", "50": "40"
}

def fetch_and_render(lat, lon, mkt, setlang, unit):
    def map_icon_code(icon_code):
        icon_code = str(icon_code)
        # Use icon_map if exists, otherwise fallback to "44" (default MSN fallback icon)
        return icon_map.get(icon_code, "44")

    session = requests.Session()
    session.trust_env = False
    session.proxies = {}

    resp = session.get(
        "https://assets.msn.com/service/weather/overview",
        params={
            "apiKey": "j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo",
            "cm": mkt,
            "locale": setlang,
            "lon": lon,
            "lat": lat,
            "units": unit,
            "includeWeatherTrends": "true",
            "includeCalendar": "false",
            "weatherTrendsScenarios": "OverviewSummary,Summary,TemperatureTrend,ClimateSummary",
            "days": 10,
            "insights": 1
        },
        timeout=10,
        verify=False
    )
    data = resp.json()

    values = data.get("value", [])
    if not values:
        raise RuntimeError("No value in response")
    resps = values[0].get("responses", [])
    if not resps:
        raise RuntimeError("No responses entry")
    weather_wrapped = resps[0].get("weather", [])
    if not weather_wrapped:
        raise RuntimeError("No weather payload")
    w = weather_wrapped[0]

    # Current weather
    cur = w.get("current", {})
    cur_icon_code = str(cur.get("icon", "na"))
    cur_icon_filename = map_icon_code(cur_icon_code)
    bdi_current = {
        "Temperature": cur.get("temp", 0),
        "FeelsLike": cur.get("feels", 0),
        "Icon": f"/s/weather/55x45/",
        "IconCode": cur_icon_filename,
        "Caption": cur.get("cap", "").capitalize(),
        "ProviderCaption": cur.get("cap", ""),
        "WindSpeed": str(cur.get("windSpd", 0)),
        "WindDirection": cur.get("windDir", ""),
        "UV": cur.get("uv", 0),
        "Humidity": cur.get("rh", 0),
        "DewPoint": cur.get("dew", 0),
        "Barometer": cur.get("baro", 0),
        "Visibility": cur.get("vis", 0),
        "DayNightIndicator": cur.get("dayNight", "d"),
        "ObservationTime": {"UTCOffset": 0, "UTCTime": 0}
    }

    # Daily forecast
    days = w.get("forecast", {}).get("days", [])[:10]
    daily_list = []
    for d in days:
        dc = d.get("hourly", [])
        if not dc:
            continue
        first = dc[0]
        ft = int(datetime.fromisoformat(first.get("valid")).timestamp())
        icon_code = str(first.get("icon", "na"))
        icon_filename = map_icon_code(icon_code)
        daily_list.append({
            "TempHigh": max(h.get("temp", 0) for h in dc),
            "TempLow": min(h.get("temp", 0) for h in dc),
            "Sunrise": 0,
            "Sunset": 0,
            "Caption": first.get("cap", "").capitalize(),
            "NightProviderCaption": first.get("cap", "").capitalize(),
            "Date": ft * 10000000 + 116444736000000000,
            "Icon": f"/s/weather/89x89/{icon_filename}.png",
            "IconCode": icon_code,
            "NightIconCode": icon_code,
            "PrecipChance": first.get("precip", 0),
            "NightPrecipChance": first.get("precip", 0),
            "Humidity": first.get("rh", 0),
            "NightHumidity": first.get("rh", 0),
            "UV": first.get("uv", 0),
            "WindSpeed": str(first.get("windSpd", 0)),
            "NightWindSpeed": str(first.get("windSpd", 0)),
            "WindDirection": first.get("windDir", ""),
            "NightWindDirection": first.get("windDir", "")
        })

    # Hourly forecast
    hr = []
    for h in w.get("hourly", [])[:16]:
        t = int(datetime.fromisoformat(h.get("valid")).timestamp())
        icon_code = str(h.get("icon", "na"))
        icon_filename = map_icon_code(icon_code)
        hr.append({
            "Time": t * 10000000 + 116444736000000000,
            "ProviderCaption": h.get("cap", ""),
            "Caption": h.get("cap", ""),
            "Temp": h.get("temp", 0),
            "PrecipChance": h.get("precip", 0),
            "FeelsLike": h.get("feels", 0),
            "WindDirection": h.get("windDir", ""),
            "WindSpeed": str(h.get("windSpd", 0)),
            "IconCode": icon_code,
            "Icon": f"/s/weather/55x45/{icon_filename}.png"
        })

    # Final response
    response_data = {
        "BdiGeneric_BingResponse_1_0": {
            "Responses": [{
                "TempUnit": unit.upper(),
                "CurrentMonth": datetime.utcnow().month,
                "CurrentConditionProvider": setlang,
                "CurrentConditionLink": {"Url": "https://assets.msn.com/", "K": 0},
                "DefaultProvider": "Foreca",
                "CurrentWeather": bdi_current,
                "CurrentConditionListPerProvider": [{"ProviderName": "Foreca", "CurrentCondition": bdi_current}],
                "AlertsCount": len(w.get("alerts", [])),
                "IsTripPlanAvailable": True,
                "IsMapsAvailable": True,
                "IsHourlyForecastByDayAvailable": True,
                "DailyForecast": [{
                    "Provider": "Foreca",
                    "CurrentLink": {"Url": "https://assets.msn.com/"},
                    "DailyConditions": daily_list
                }],
                "HourlyListPerProvider": [{
                    "ProviderName": "Foreca",
                    "HourlyTimeInterval": 1,
                    "HourlyConditionList": hr
                }]
            }],
            "WeatherAreaId": ""
        }
    }

    return response_data

MSN_URL = "https://assets.msn.com/service/weather/weathertrends"

FIELD_MAP = {
    "41": "AvgTemp",
    "43": "MaxTemp",
    "44": "MinTemp",
    "45": "Precipitation",
    "46": "Visibility",
    "48": "Windspeed",
    "49": "Humidity",
    "50": "FoggyDayCount",
    "51": "RainyDayCount",
    "52": "SnowyDayCount",
    # Additional known fields not in original map but present in example:
    "53": "MaxRecordedTemp",       # You might need to adjust these codes accordingly
    "54": "MaxRecordedTempDate",
    "55": "MinRecordedTemp",
    "56": "MinRecordedTempDate",
    "57": "SnowDepth",
    # Add others if needed
}

# Helper to convert datetime to .NET ticks (100-ns intervals since 0001-01-01)
def datetime_to_dotnet_ticks(dt):
    if dt is None:
        return None
    # .NET ticks start at 0001-01-01 00:00:00
    epoch = datetime(1, 1, 1, tzinfo=timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    delta = dt - epoch
    ticks = int(delta.total_seconds() * 10**7)  # 10 million ticks per second
    return ticks

def fetch_monthly_aggregated_weather(
    lat, lon,
    unit="C",
    start_date="20240901", end_date="20250831",
    api_key="j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo"
):
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
    }

    params = {
        "apiKey": api_key,
        "cm": "en-us",
        "locale": "en-us",
        "lat": lat,
        "lon": lon,
        "units": unit,
        "user": "m-37CBFEDAFF0669201DB4E8FDFEBA682C",
        "ocid": "msftweather",
        "includeWeatherTrends": "true",
        "startDate": start_date,
        "endDate": end_date
    }

    resp = requests.get(MSN_URL, params=params, headers=headers, verify=False)
    resp.raise_for_status()
    data = resp.json()

    try:
        response = data["value"][0]["responses"][0]
        trend_chart = response["trendChart"]
        temp_unit = response.get("TempUnit", unit.upper())
        wind_unit = response.get("WindUnit", "KM" if unit.upper() == "C" else "MI")
    except (KeyError, IndexError):
        raise ValueError("Expected trendChart structure not found in API response")

    # Aggregate daily trendDays by month
    monthly_buckets = {}
    for date_str, day_block in trend_chart.items():
        month = datetime.fromisoformat(date_str).month
        if month not in monthly_buckets:
            monthly_buckets[month] = []
        monthly_buckets[month].append(day_block.get("trendDays", {}))

    monthly_data = []
    # Initialize stats counters with all expected keys from example structure
    stats = {
        "NumAvgSunshineHoursEntities": 0,
        "NumCycloneRiskMonths": 0,
        "NumFloodRiskMonths": 0,
        "NumFoggyDayCountEntities": 0,
        "NumHailDayCountEntities": 0,
        "NumHumidityEntities": 0,
        "NumHurricaneRiskMonths": 0,
        "NumMaxRecordedTempDateEntities": 0,
        "NumMaxRecordedTempEntities": 0,
        "NumMinRecordedTempDateEntities": 0,
        "NumMinRecordedTempEntities": 0,
        "NumPrecipitationEntities": 0,
        "NumRainyDayCountEntities": 0,
        "NumSeaTempEntities": 0,
        "NumSnowDepthEntities": 0,
        "NumSnowyDayCountEntities": 0,
        "NumThunderDayCountEntities": 0,
        "NumThunderstormRiskMonths": 0,
        "NumTornadoDayCountEntities": 0,
        "NumTornadoRiskMonths": 0,
        "NumVisibilityEntities": 0,
        "NumWindspeedEntities": 0,
    }

    def safe_avg(values):
        vals = [v for v in values if v is not None]
        if vals:
            return round(sum(vals) / len(vals), 2)
        return None

    for month in sorted(monthly_buckets):
        entries = monthly_buckets[month]

        # Build aggregated record with all needed fields (set default nulls/empty)
        agg = {
            "Key": str(month),
            "AvgSunshineHours": None,
            "AvgTemp": None,
            "FoggyDayCount": None,
            "HailDayCount": None,
            "Humidity": None,
            "MaxRecordedTemp": None,
            "MaxRecordedTempDate": None,
            "MaxTemp": None,
            "MinRecordedTemp": None,
            "MinRecordedTempDate": None,
            "MinTemp": None,
            "Precipitation": None,
            "RainyDayCount": None,
            "SeaTemp": None,
            "SnowDepth": "",
            "SnowyDayCount": None,
            "TornadoDayCount": None,
            "Visibility": None,
            "Windspeed": None,
        }

        # AvgSunshineHours, HailDayCount, SeaTemp, TornadoDayCount are not in original FIELD_MAP or example — keep nulls as per example

        # Compute averages or aggregate values for fields present in FIELD_MAP
        # Plus handle recorded temp and recorded temp dates specially if data is available
        # The keys for MaxRecordedTempDate and MinRecordedTempDate are not defined in original FIELD_MAP
        # so they might come from different trendDay keys or we skip unless data present.

        # Map fields from daily trendDays entries
        # Extract values from each day and compute aggregates for all required fields
        # Special handling for dates: need to parse if available and convert to ticks

        # Helper: collect daily values for a code from entries
        def get_daily_values(code):
            return [d.get(code) for d in entries if code in d and d[code] is not None]

        # AvgTemp, MaxTemp, MinTemp, Precipitation, Visibility, Windspeed, Humidity, FoggyDayCount, RainyDayCount, SnowyDayCount
        for code, field in FIELD_MAP.items():
            vals = get_daily_values(code)
            if vals:
                avg_val = safe_avg(vals)
                agg[field] = avg_val
                stats_key = f"Num{field}Entities"
                if stats_key in stats:
                    stats[stats_key] += 1

        # For MaxRecordedTemp, MinRecordedTemp, MaxRecordedTempDate, MinRecordedTempDate
        # We do not have these keys in FIELD_MAP, so try to extract from response if present:

        # Try extracting MaxRecordedTemp, MinRecordedTemp, MaxRecordedTempDate, MinRecordedTempDate from response if present
        # Else keep as None

        # Example of possible fields (you might need to adapt according to your real API structure)
        max_recorded_temp = response.get("MaxRecordedTemp")
        if max_recorded_temp is not None:
            agg["MaxRecordedTemp"] = round(float(max_recorded_temp), 2)
            stats["NumMaxRecordedTempEntities"] += 1

        min_recorded_temp = response.get("MinRecordedTemp")
        if min_recorded_temp is not None:
            agg["MinRecordedTemp"] = round(float(min_recorded_temp), 2)
            stats["NumMinRecordedTempEntities"] += 1

        # For dates, assume they're ISO8601 strings in the response or None
        max_recorded_temp_date_str = response.get("MaxRecordedTempDate")
        if max_recorded_temp_date_str:
            try:
                dt_max = datetime.fromisoformat(max_recorded_temp_date_str)
                agg["MaxRecordedTempDate"] = datetime_to_dotnet_ticks(dt_max)
                stats["NumMaxRecordedTempDateEntities"] += 1
            except Exception:
                agg["MaxRecordedTempDate"] = None

        min_recorded_temp_date_str = response.get("MinRecordedTempDate")
        if min_recorded_temp_date_str:
            try:
                dt_min = datetime.fromisoformat(min_recorded_temp_date_str)
                agg["MinRecordedTempDate"] = datetime_to_dotnet_ticks(dt_min)
                stats["NumMinRecordedTempDateEntities"] += 1
            except Exception:
                agg["MinRecordedTempDate"] = None

        # SnowDepth (string) if available
        snow_depth = response.get("SnowDepth", "")
        agg["SnowDepth"] = snow_depth if snow_depth is not None else ""

        monthly_data.append(agg)

    result = {
        "BdiGeneric_BingResponse_1_0": {
            "AppNS": "AppEx",
            "Responses": [{
                "AppNS": "AppEx",
                "AvoidSeasonMonths": [],
                "BestSeasonMonths": [],
                "CurrentMonth": None,
                "DataAttributions": {
                    "DefaultDataProvider": {"ProviderName": "Weather Trends"}
                },
                "ExtractedLocationName": None,
                "IsCurrentWeatherAvailable": None,
                "IsMapsAvailable": None,
                "LocationName": None,
                "MonthSeasonType": 0,
                "MonthlyAggregatedData": monthly_data,
                "MonthlyAggregatedDataStats": stats,
                "OffSeasonMonths": [],
                "TempUnit": temp_unit,
                "WindUnit": wind_unit
            }],
            "Units": {
                "distance": "km",
                "height": "cm",
                "pressure": "mb",
                "speed": "kmph" if unit.upper() == "C" else "mph",
                "system": "Metric" if unit.upper() == "C" else "Imperial",
                "temperature": f"‎°{unit.upper()}",
                "time": "s"
            }
        }
    }

    # Fix CurrentMonth to current month number as string (example had "4")
    result["BdiGeneric_BingResponse_1_0"]["Responses"][0]["CurrentMonth"] = str(datetime.now().month)

    return result

@app.route('/weather', methods=["GET", "POST"])
@app.route('/appex/DesktopInApp/OverviewData', methods=["GET", "POST"])
def get_weather():
    action = request.args.get("a", "")
    
    # Common query param parsing
    try:
        lat = float(request.args.get("latitude") or request.args.get("lat") or request.args.get("q1"))
        lon = float(request.args.get("longitude") or request.args.get("lon") or request.args.get("q2"))
        mkt = request.args.get("mkt", "pt-BR")
        setlang = request.args.get("setlang", mkt)
        unit = request.args.get("tempUnit") or request.args.get("units") or request.args.get("q4") or "Metric"
    except Exception as e:
        return jsonify({"error": "Missing or invalid coordinates"}), 400

    try:
        if action == "WeatherOverviewByLatLongV1":
            # Normal overview forecast (e.g. 5-day or current)
            data = fetch_and_render(lat, lon, mkt, setlang, unit)
            return jsonify(data)

        elif action == "WeatherByLatLongV1":
            # Monthly climate overview for TripPlanner etc.
            data = fetch_monthly_aggregated_weather(lat, lon, unit)
            return jsonify(data)

        else:
            return jsonify({"error": f"Invalid action: {action}"}), 400

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


    


API_KEY = "j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo"
BASE_URL = "https://assets.msn.com/service/weather/overview"

def to_ticks(dt):
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    delta = dt.astimezone(timezone.utc) - epoch
    return int(621355968000000000 + delta.total_seconds() * 1e7)

@app.route("/appex/DesktopInApp/DayDrillDownData")
def day_drilldown():
    lat = request.args.get("latitude")
    lon = request.args.get("longitude")
    units = request.args.get("tempUnit", "Metric")
    locale = request.args.get("mkt", "en-US")

    if not lat or not lon:
        return jsonify({"error": "Missing latitude or longitude"}), 400

    params = {
        "apiKey": API_KEY,
        "cm": locale,
        "locale": locale,
        "lat": lat,
        "lon": lon,
        "units": units,
        "includeWeatherTrends": "true",
        "includeCalendar": "false",
        "weatherTrendsScenarios": "OverviewSummary,Summary,TemperatureTrend,ClimateSummary",
        "days": request.args.get("days", "10"),
        "insights": "1"
    }

    try:
        resp = requests.get(BASE_URL, params=params, verify=False)
        if resp.status_code != 200:
            return jsonify({"error": "MSN API request failed", "status": resp.status_code}), 502

        raw = resp.json()
        value = raw.get("value", [])
        if not value or not isinstance(value, list):
            return jsonify({"error": "Invalid API structure (missing or invalid 'value')"}), 500

        responses = value[0].get("responses", [])
        if not responses or not isinstance(responses, list):
            return jsonify({"error": "Invalid API structure (missing or invalid 'responses')"}), 500

        weather = responses[0].get("weather", {})
        # Defensive: if weather is a list, take first element
        if isinstance(weather, list):
            if weather:
                weather = weather[0]
            else:
                return jsonify({"error": "Empty 'weather' list"}), 500
        elif not isinstance(weather, dict):
            return jsonify({"error": "Invalid 'weather' data format"}), 500

        forecast = weather.get("forecast", {})
        # Defensive: forecast can sometimes be a list
        if isinstance(forecast, list):
            if forecast:
                forecast = forecast[0]
            else:
                return jsonify({"error": "Empty 'forecast' list"}), 500
        elif not isinstance(forecast, dict):
            return jsonify({"error": "Invalid 'forecast' data format"}), 500

        forecast_days = forecast.get("days", [])
        almanac = forecast.get("almanac", {})

        mapped_days = []
        for day in forecast_days:
            hourly_blocks = day.get("hourly", [])
            Hrly = []
            for h in hourly_blocks:
                try:
                    valid_dt = datetime.fromisoformat(h["valid"])
                    Hrly.append({
                        "Tm": to_ticks(valid_dt),
                        "Temp": h.get("temp"),
                        "Icn": str(h.get("icon")),
                        "Cptn": h.get("summary"),
                        "PrcpChnc": int(h.get("precip", 0)),
                        "FlsLk": h.get("feels"),
                        "wndSpd": h.get("windSpd")
                    })
                except Exception:
                    continue  # skip malformed hourly entries

            day_tm = to_ticks(datetime.fromisoformat(hourly_blocks[0]["valid"])) if hourly_blocks else None

            mapped_days.append({
                "Provid": "MSN",
                "Intrvl": 1,
                "Hrly": Hrly,
                "Tm": day_tm
            })

        result = {
            "hourly": {
                "FtchTm": to_ticks(datetime.utcnow()),
                "Days": mapped_days
            },
            "historical": {
                "Days": almanac.get("Days", []),
                "Units": almanac.get("Units", {})
            }
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/weatherservice.svc/mapcluster', methods=['GET'])
def map_cluster():
    # Read query params (optional usage here)
    lat = request.args.get('lat')
    lon = request.args.get('long')
    iso = request.args.get('iso')
    mkt = request.args.get('mkt')
    unit = request.args.get('unit')
    fulldata = request.args.get('fulldata')
    client_version = request.args.get('Client-AppVersion')

    # Static example response (your provided JSON)
    response_data = {
        "CountryBounds": {
            "East": "12.54",
            "North": "60.78",
            "South": "49.96",
            "West": "-18.28"
        },
        "MapTypes": [
            {
                "Alpha": "1",
                "Height": "1122",
                "LegendDataList": [
                    {
                        "EndOffset": "50",
                        "Glyph": "",
                        "Layout": "1",
                        "LegendHeight": "8",
                        "LegendLabels": ["-30","-20","-10","0","10","20","30","40","50"],
                        "LegendOrder": "1",
                        "LegendUnit": "C",
                        "LegendUrl": "https://appexneuprodweather.blob.core.windows.net/resources/legends/Temperature_Today_enUS_C.png",
                        "LegendWidth": "450",
                        "Padding": "",
                        "StartOffset": "0"
                    }
                ],
                "MapBounds": {
                    "East": "64.0",
                    "North": "77.0",
                    "South": "25.0",
                    "West": "-35.5"
                },
                "MapSubType": "today",
                "MapType": "temperature",
                "PredictionTime": "041116030000",
                "SnapTime": "041116060000",
                "Url": "https://appexneuprodweather.blob.core.windows.net/temptoeu041116030000/20160411_0600_v00300_temperature.nc.europe.png",
                "Width": "1132"
            },
            {
                "Alpha": "0.8",
                "Height": "1122",
                "LegendDataList": [
                    {
                        "EndOffset": "25",
                        "Glyph": "",
                        "Layout": "1",
                        "LegendHeight": "8",
                        "LegendLabels": ["0.1","2","5","20","100"],
                        "LegendOrder": "1",
                        "LegendUnit": "mm/h",
                        "LegendUrl": "https://appexneuprodweather.blob.core.windows.net/resources/legends/Precipitation_Forecast_enUS_C.png",
                        "LegendWidth": "450",
                        "Padding": "",
                        "StartOffset": "25"
                    }
                ],
                "MapBounds": {
                    "East": "64.0",
                    "North": "77.0",
                    "South": "25.0",
                    "West": "-35.5"
                },
                "MapSubType": "forecast",
                "MapType": "precipitation",
                "PredictionTime": "041116030000",
                "SnapTime": "041116060000",
                "Url": "https://appexneuprodweather.blob.core.windows.net/pcpnfceu041116030000/20160411_0600_v00300_precipitation.nc.europe.png",
                "Width": "1132"
            },
            {
                "Alpha": "1",
                "Height": "1123",
                "LegendDataList": [
                    {
                        "EndOffset": "0",
                        "Glyph": "",
                        "Layout": "2",
                        "LegendHeight": "8",
                        "LegendLabels": ["Lowest","Highest"],
                        "LegendOrder": "1",
                        "LegendUnit": "",
                        "LegendUrl": "https://appexneuprodweather.blob.core.windows.net/resources/legends/Satellite_Observation_enUS_C.png",
                        "LegendWidth": "450",
                        "Padding": "",
                        "StartOffset": "0"
                    }
                ],
                "MapBounds": {
                    "East": "64.0",
                    "North": "77.0",
                    "South": "25.0",
                    "West": "-35.5"
                },
                "MapSubType": "observation",
                "MapType": "satellite",
                "PredictionTime": "041116050000",
                "SnapTime": "041116050000",
                "Url": "https://appexneuprodweather.blob.core.windows.net/stltobeu041116050000/20160411_0500_brightness_temperature.nc.europe.png",
                "Width": "1132"
            },
            {
                "Alpha": "1",
                "Height": "1122",
                "MapBounds": {
                    "East": "64.0",
                    "North": "77.0",
                    "South": "25.0",
                    "West": "-35.5"
                },
                "MapSubType": "forecast",
                "MapType": "clouds",
                "PredictionTime": "041116030000",
                "SnapTime": "041116060000",
                "Url": "https://appexneuprodweather.blob.core.windows.net/cldfceu041116030000/20160411_0600_v00300_cloud_cover.nc.europe.png",
                "Width": "1132"
            }
        ],
        "RegionName": "europe"
    }

    return jsonify(response_data)    
    



@app.route('/configservice.svc/imageconfig')
def serve_imgbg():
    return send_file('bgmsn.json', mimetype='application/json')


@app.route('/img/panoramaBackgrounds/<icon_code>.jpg')
@app.route('/img/panoramaBackgrounds/<icon_code>_lowres.jpg')
def get_panorama_background(icon_code):
    folder = os.path.join(BASE_DIR, 'img', 'panoramaBackgrounds')
    filename = f"{icon_code}.jpg"
    file_path = os.path.join(folder, filename)

    if not os.path.exists(file_path):
        return abort(404)

    return send_from_directory(folder, filename)

@app.route('/img/big/default/hero/<icon_code>.jpg')
@app.route('/img/big/default/hero/<icon_code>_lowres.jpg')
def get_panorama_backgroundMSN(icon_code):
    folder = os.path.join(BASE_DIR, 'img', 'panoramaBackgrounds')
    filename = f"{icon_code}.jpg"
    file_path = os.path.join(folder, filename)

    if not os.path.exists(file_path):
        return abort(404)

    return send_from_directory(folder, filename)

@app.route('/img/big/default/fav/<icon_code>.jpg')
def get_favorites_backgroundss(icon_code):
    folder = os.path.join(BASE_DIR, 'img', 'favoritesBackgrounds')
    filename = f"{icon_code}.jpg"
    file_path = os.path.join(folder, filename)

    if not os.path.exists(file_path):
        return abort(404)

    return send_from_directory(folder, filename)


@app.route('/img/favoritesBackgrounds/<icon_code>.jpg')
def get_favorites_background(icon_code):
    folder = os.path.join(BASE_DIR, 'img', 'favoritesBackgrounds')
    filename = f"{icon_code}.jpg"
    file_path = os.path.join(folder, filename)

    if not os.path.exists(file_path):
        return abort(404)

    return send_from_directory(folder, filename)


def fetch_article(lang_code, count=10):
    url = (
        "https://api.msn.com:443/news/feed/pages/channelfeed"
        "?activityId=38A085DC-3C51-41B7-A36F-19030D0F56A8"
        "&timeOut=10000&scn=ANON&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
        f"&cm={lang_code}&User=m-00F1EE5495926F9315A5F85194C56EAA&newsSkip=48&$skip=2"
    )
    r = requests.get(url, verify=False)
    r.raise_for_status()
    data = r.json()

    articles = []
    for section in data.get("sections", []):
        for card in section.get("cards", []):
            if card.get("type") == "article" and isinstance(card.get("images"), list) and card["images"]:
                provider = card.get("provider", {})
                favicon = provider.get("largeFaviconUrl") or provider.get("logoUrl", "")
                articles.append({
                    "title": card.get("title", ""),
                    "abstract": card.get("abstract", ""),
                    "img_url": card["images"][0].get("url", ""),
                    "source": provider.get("name", ""),
                    "favicon": favicon
                })
                if len(articles) >= count:
                    return articles
    raise ValueError("Not enough valid articles found")

def replace_placeholders(obj, articles):
    flat_map = {}
    for i, article in enumerate(articles):
        flat_map.update({
            f"{{headline{i}}}": article.get("title", ""),
            f"{{abstract{i}}}": article.get("abstract", ""),
            f"{{byline{i}}}": article.get("source", ""),
            f"{{attribution{i}}}": article.get("source", ""),
            f"{{alttext{i}}}": article.get("title", ""),
            f"{{img_url{i}}}": article.get("img_url", ""),
            f"{{name{i}}}": article.get("source", ""),
            f"{{kicker{i}}}": article.get("title", ""),
            f"{{favicon{i}}}": article.get("favicon", ""),
            f"{{published{i}}}": "",
            f"{{updated{i}}}": "",
            f"{{lastmodified{i}}}": "",
            f"{{caption{i}}}": article.get("abstract", "")
        })

    def deep_replace(value):
        if isinstance(value, dict):
            return {k: deep_replace(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [deep_replace(v) for v in value]
        elif isinstance(value, str):
            for key, val in flat_map.items():
                value = value.replace(key, val)
            return value
        else:
            return value

    return deep_replace(obj)

@app.route("/cg/v7/<lang>/news/today.js")
def news_todays(lang):
    try:
        code = lang.lower()
        if code == "pt-br":
            collection_id = "rt_Brazil"
            market = "pt-br"
        else:
            collection_id = "rt_TopStories"
            market = code

        articles = fetch_article(market, count=10)

        # Load and parse placeholder template
        with open("heropage_placeholder.json", "r", encoding="utf-8") as f:
            template = json.load(f)

        filetime = int(datetime.now(tz=timezone.utc).timestamp() * 10**7) + 130000000000000000
        template["lastModified"] = {"utctime": filetime}

        for cluster in template.get("clusters", []):
            if isinstance(cluster, dict):
                cluster["lastModified"] = {"utctime": filetime}

        # Replace placeholders with real article data
        filled_json = replace_placeholders(template, articles)

        return jsonify(filled_json)

    except Exception as e:
        return jsonify({"error": str(e)}), 500



BASE_TITLES = {
    "hero": "Top Story",
    "getting_started": "Getting Started",
    "topStories": "Headlines",
    "rt_Noticias": "News",
    "rt_Entertainment": "Entertainment",
    "rt_Deportes": "Sports",
    "rt_Dinero": "Money",
    "rt_Videos": "Videos",
    "rt_Clima": "Weather",
    "rt_Estilos": "Lifestyle",
    "rt_Autos": "Autos",
    "mySources": "_MySources_",
    "nextSteps": "More Options"
}

CMS_CATEGORIES = [
    "rt_Noticias", "rt_Entertainment", "rt_Deportes", "rt_Dinero",
    "rt_Videos", "rt_Clima", "rt_Estilos", "rt_Autos"
]

def translate_titles(lang_code):
    target_lang = lang_code.split("-")[0]  # e.g. "es" from "es-mx"
    translator = GoogleTranslator(source='en', target=target_lang)

    translations = {}
    for key, english_text in BASE_TITLES.items():
        # Skip translating system placeholder keys
        if english_text.startswith("_") and english_text.endswith("_"):
            translations[key] = english_text
        else:
            try:
                translations[key] = translator.translate(english_text)
            except Exception:
                translations[key] = english_text  # fallback
    return translations

@app.route("/appexnews/bingdaily/v1/<lang>/clusterDefinitions.json")
def cluster_definitions(lang):
    lang_code = lang.lower()
    region = lang_code.upper()

    titles = translate_titles(lang_code)

    clusters = [
        {
            "server": True,
            "pinned": True,
            "title": titles["hero"],
            "guid": "hero",
            "clusterType": "NewsApp.Controls.HeroControl",
            "providerConfiguration": {
                "providerType": "NewsApp.DataProviders.CMS.DataProvider",
                "categoryKey": "hero",
                "strategy": "hero",
                "market": region
            }
        },
        {
            "server": True,
            "title": titles["getting_started"],
            "guid": "TempCluster",
            "clusterType": "NewsApp.Controls.TempClusterWrapper",
            "providerConfiguration": {
                "providerType": "NewsApp.DataProviders.TempClusterProvider",
                "categoryKey": "GettingStarted",
                "strategy": "GettingStarted",
                "market": region
            }
        },
        {
            "server": True,
            "title": titles["topStories"],
            "guid": f"topStories.{region}",
            "clusterType": "NewsApp.Controls.CategoryControl",
            "providerConfiguration": {
                "providerType": "NewsApp.DataProviders.CMS.DataProvider",
                "categoryKey": "topStories",
                "market": region
            }
        }
    ]

    for cat in CMS_CATEGORIES:
        clusters.append({
            "server": True,
            "title": titles[cat],
            "guid": f"{cat}.{region}",
            "clusterType": "NewsApp.Controls.CategoryControl",
            "providerConfiguration": {
                "providerType": "NewsApp.DataProviders.CMS.DataProvider",
                "categoryKey": cat,
                "market": region,
                **({"categoryAdKey": "ENTN"} if cat == "rt_Entertainment" else {})
            }
        })

    # MySources and NextSteps
    clusters.append({
        "server": True,
        "title": titles["mySources"],
        "guid": "MySources",
        "clusterType": "NewsJS.Personalization.MySourcesControl",
        "providerConfiguration": {
            "categoryKey": "mySources",
            "market": region
        }
    })

    clusters.append({
        "server": True,
        "title": titles["nextSteps"],
        "guid": "NextSteps",
        "clusterType": "NewsApp.Controls.TempClusterWrapper",
        "providerConfiguration": {
            "providerType": "NewsApp.DataProviders.TempClusterProvider",
            "categoryKey": "NextSteps",
            "strategy": "NextSteps",
            "market": region
        }
    })

    return jsonify({
        "editorialMarket": region,
        "version": "3306",
        "clustersDefinition": clusters
    })


@app.route('/ecc/v1/<lang>/News/Sources.js')
def news_sources(lang):
    # Optionally handle Client-AppVersion query parameter
    client_version = request.args.get('Client-AppVersion', '')

    # Sample JSON data structure for RSSSourcePage
    data = {
        "feedNamesArray": [
            "World News",
            "Technology",
            "Sports"
        ],
        "feedUrlsArray": [
            "https://example.com/rss/worldnews.xml",
            "https://example.com/rss/tech.xml",
            "https://example.com/rss/sports.xml"
        ],
        "displayname": "Example News Feeds",
        "isCustomRSS": True
    }

    return jsonify(data) 


    
@app.route('/cg/v5/PT-BR/Weather/getStartedBlueGA.js')
def get_started_blue_ga():
    data = {
        "clusters": [
            {
                "entityList": {
                    "categoryName": "Get Started",
                    "collectionId": "MSN_Weather_Get_Steps",
                    "entities": [
                        {
                            "entityType": "Entity",
                            "content": {
                                "abstract": "<p xmlns=\"http://www.w3.org/1999/xhtml\">Set your location to get accurate weather updates for your area.</p>",
                                "headline": "<p xmlns=\"http://www.w3.org/1999/xhtml\">Set Location</p>",
                                "source": {}
                            },
                            "destination": "//application/view?entitytype=pano&panoid=set_location"
                        },
                        {
                            "entityType": "Entity",
                            "content": {
                                "abstract": "<p xmlns=\"http://www.w3.org/1999/xhtml\">Check the hourly and daily weather forecasts to plan your day.</p>",
                                "headline": "<p xmlns=\"http://www.w3.org/1999/xhtml\">View Forecast</p>",
                                "source": {}
                            },
                            "destination": "//application/view?entitytype=pano&panoid=view_forecast"
                        },
                        {
                            "entityType": "Entity",
                            "content": {
                                "abstract": "<p xmlns=\"http://www.w3.org/1999/xhtml\">Customize weather alerts to stay informed about severe weather.</p>",
                                "headline": "<p xmlns=\"http://www.w3.org/1999/xhtml\">Customize Alerts</p>",
                                "source": {}
                            },
                            "destination": "//application/view?entitytype=pano&panoid=customize_alerts"
                        },
                        {
                            "entityType": "Entity",
                            "content": {
                                "abstract": "<p xmlns=\"http://www.w3.org/1999/xhtml\">Add multiple cities to monitor weather in different locations.</p>",
                                "headline": "<p xmlns=\"http://www.w3.org/1999/xhtml\">Add Cities</p>",
                                "source": {}
                            },
                            "destination": "//application/view?entitytype=pano&panoid=add_cities"
                        }
                    ]
                },
                "type": "EntityList",
                "lastModified": {
                    "utctime": 130501072120000000
                }
            }
        ]
    }

    response = jsonify(data)
    response.headers['Content-Type'] = 'application/json; charset=utf-8'
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response


TMDB_API_KEY = "3a2179e889bf56ef84d1885c1a119d07"
TMDB_BASE_URL = "https://api.themoviedb.org/3/search/movie"

@app.route("/pt-BR/video/feeds/1.2/videolivetile")
def video_livetile():
    query = "tries"
    params = {
        "api_key": TMDB_API_KEY,
        "query": query
    }

    response = requests.get(TMDB_BASE_URL, params=params)
    data = response.json()

    # Filter all valid movies
    valid_movies = [
        m for m in data.get("results", [])
        if m.get("poster_path") and m.get("title") and m.get("overview", "").strip()
    ]

    if not valid_movies:
        return Response("<!-- No valid movie found -->", status=404, mimetype="application/xml")

    # Pick a random one
    movie = random.choice(valid_movies)

    # Format fields safely
    title = html.escape(movie["title"])
    overview = html.escape(movie["overview"].strip())
    if len(overview) > 140:
        overview = overview[:137] + "..."

    poster_url = f"https://image.tmdb.org/t/p/w500{movie['poster_path']}"

    tile_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<tile>
  <visual version="2" lang="pt-BR">
    <binding template="TileSquare150x150PeekImageandText04" fallback="TileSquareText04" branding="name">
      <image id="1" src="{poster_url}" alt=""/>
      <text id="1">{title}</text>
      <text id="2">{overview}</text>
    </binding>
    <binding template="TileWide310x150SmallImageAndText04" fallback="TileWideSmallImageAndText03" branding="name">
      <image id="1" src="{poster_url}" alt=""/>
      <text id="1">{title}</text>
      <text id="2">{overview}</text>
    </binding>
    <binding template="TileSquare310x310ImageAndTextOverlay02" branding="name" contentId="461840954">
      <image id="1" src="{poster_url}" alt=""/>
      <text id="1">{title}</text>
      <text id="2">{overview}</text>
    </binding>
  </visual>
</tile>
"""

    return Response(tile_xml, mimetype="application/xml")

TILE_TEMPLATE = """<tile>
<visual version="2" lang="{lang}">
<binding template="TileSquare150x150PeekImageAndText04" fallback="TileSquarePeekImageAndText04">
<image id="1" src="{img}" alt=""/>
<text id="1">{title}</text>
</binding>
<binding template="TileWide310x150ImageAndText01" fallback="TileWideImageAndText01">
<image id="1" src="{img}" alt=""/>
<text id="1">{title}</text>
</binding>
<binding template="TileSquare310x310ImageAndText01">
<image id="1" src="{img}" alt=""/>
<text id="1">{title}</text>
</binding>
</visual>
</tile>"""

@app.route('/cgtile/v1/<lang>/HealthAndFitness/Home.xml')
def health_and_fitness_tile(lang):
    lang_code = lang.split('-')[0].lower()  # Extract 'pt' from 'pt-BR', etc.

    msn_api = 'https://api.msn.com/news/feed/pages/fullchannelpage'
    params = {
        'activityId': '75D0EFB1-92A6-499D-B0F3-B5B99F7FD04A',
        'timeOut': '2000',
        'scn': 'ANON',
        'apikey': '0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM',
        'cm': "en-xl",
        'User': 'a-01499A6872ED2EEAF0683375FFFFFFFF',
        'newsSkip': '0',
        'TopicId': 'Y_ae072277-638c-4c48-9b93-a52f698904bc',
        '$skip': '1'
    }

    try:
        res = requests.get(msn_api, params=params, verify=False)
        res.raise_for_status()
        data = res.json()

        cards = []
        for section in data.get('sections', []):
            if section.get('template') == 'fullchannelinfinite':
                for card in section.get('cards', []):
                    if card.get('type') == 'XFeedRiver':
                        cards = card.get('subCards', [])
                        break

        for article in cards:
            title = article.get('title')
            image_url = article['images'][0]['url'] if article.get('images') else None
            if title and image_url:
                translated = html.escape(GoogleTranslator(source='auto', target=lang_code).translate(title))
                escaped_url = html.escape(image_url)
                xml_output = TILE_TEMPLATE.format(lang=lang, title=translated, img=escaped_url)
                return Response(xml_output, content_type='application/xml')

        return Response("<tile><visual><binding><text>No content</text></binding></visual></tile>",
                        content_type='application/xml')

    except Exception as e:
        return Response(f"<error>{str(e)}</error>", content_type='application/xml', status=500)


@app.route('/HnFService.svc/GetLiveTileMetaData')
def hnf_service_tile():
    lang = request.args.get('cm', 'en-US')
    lang_code = lang.split('-')[0].lower()

    msn_api = 'https://api.msn.com/news/feed/pages/fullchannelpage'
    params = {
        'activityId': '75D0EFB1-92A6-499D-B0F3-B5B99F7FD04A',
        'timeOut': '2000',
        'scn': 'ANON',
        'apikey': '0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM',
        'cm': lang,
        'User': 'a-01499A6872ED2EEAF0683375FFFFFFFF',
        'newsSkip': '0',
        'TopicId': 'Y_ae072277-638c-4c48-9b93-a52f698904bc',
        '$skip': '1'
    }

    try:
        res = requests.get(msn_api, params=params, verify=False)
        res.raise_for_status()
        data = res.json()

        cards = []
        for section in data.get('sections', []):
            if section.get('template') == 'fullchannelinfinite':
                for card in section.get('cards', []):
                    if card.get('type') == 'XFeedRiver':
                        cards = card.get('subCards', [])
                        break

        # Use second article if available, else fallback to first
        article = cards[1] if len(cards) > 1 else (cards[0] if cards else None)

        if article:
            title = article.get('title')
            image_url = article['images'][0]['url'] if article.get('images') else None
            if title and image_url:
                translated = html.escape(GoogleTranslator(source='auto', target=lang_code).translate(title))
                escaped_url = html.escape(image_url)

                xml_output = f'''<tile>
<visual version="2" lang="{lang}">
<binding template="TileSquare150x150PeekImageAndText04" fallback="TileSquarePeekImageAndText04">
<image id="1" src="{escaped_url}" alt=""/>
<text id="1">{translated}</text>
</binding>
<binding template="TileWide310x150PeekImage03" fallback="TileWideImageAndText01">
<image id="1" src="{escaped_url}" alt=""/>
<text id="1">{translated}</text>
</binding>
<binding template="TileSquare310x310ImageAndText01">
<image id="1" src="{escaped_url}" alt=""/>
<text id="1">{translated}</text>
</binding>
</visual>
</tile>'''
                return Response(xml_output.encode('utf-16'), content_type='application/xml')

        return Response("<tiles><tile><visual><binding><text>No content</text></binding></visual></tile></tiles>",
                        content_type='application/xml; charset=UTF-16')

    except Exception as e:
        error_xml = f"<tiles><tile><error>{html.escape(str(e))}</error></tile></tiles>"
        return Response(error_xml.encode('utf-16'), content_type='application/xml', status=500)



@app.route('/cg/v5/<lang>/Finance/Today.js')
def finance_todaysss(lang):
    template_path = os.path.join(JSON_FOLDER, 'EditorialNewsDataProvider.json')
    if not os.path.exists(template_path):
        return abort(404, 'today.json not found')

    with open(template_path, 'r', encoding='utf-8') as f:
        template = f.read()

    def clean(text):
        if not text:
            return ''
        text = re.sub(r'<[^>]*>', '', text)
        return text.replace('"', '\\"').strip()  # Escape double quotes

    def iso_to_filetime(iso_string):
        try:
            dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
            filetime = int((dt - datetime(1601, 1, 1, tzinfo=timezone.utc)).total_seconds() * 10**7)
            return str(filetime)
        except Exception:
            return "0"

    def fetch_all_cards(api_url, max_pages=2):
        cards = []
        next_url = api_url
        for _ in range(max_pages):
            try:
                res = requests.get(next_url, timeout=5, verify=False)
                res.raise_for_status()
                data = res.json()
                cards.extend(data.get("subCards", []))
                next_url = data.get("nextPageUrl")
                if not next_url:
                    break
            except Exception as e:
                print("MSN API error:", e)
                break
        return cards

    MSN_API_URL = (
        "https://assets.msn.com/service/MSN/Feed/me"
        "?$top=30&DisableTypeSerialization=true"
        "&activityId=53E85FDC-769C-47FD-88A6-130B93B8EE7D"
        "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
        f"&cm={lang}&contentType=article&it=web"
        "&query=finance_latest&queryType=myfeed"
        "&responseSchema=cardview&scn=ANON"
        "&timeOut=2000"
        "&user=m-31438E9A21C9613A37BC9B2C209E6070"
        "&wrapodata=false"
    )

    cards = fetch_all_cards(MSN_API_URL)

    try:
        top = cards[0]
        image_url = ""
        if top.get("images"):
            image_url = top["images"][0].get("url", "")
        image_url = image_url.replace("https://", "http://") if image_url else "http://i.ibb.co/VpPvLGJC/Hero-Image.jpg"

        replacements = {
            "{first_finance_article}": clean(top.get("title")),
            "{finance_article_title}": clean(top.get("abstract")),
            "{favicon_url}": top.get("faviconUrl", "https://assets.msn.com/favicon.ico"),
            "{provider_name}": clean(top.get("providerName", "MSN Finance")),
            "{attribution}": clean(top.get("attribution", "MSN")),
            "{published_first_finance_article}": iso_to_filetime(top.get("publishedDateTime", "")),
            "{last_modified_final_article}": iso_to_filetime(top.get("lastModifiedDateTime", "")),
            "{last_modified_entity_1}": iso_to_filetime(top.get("lastModifiedDateTime", "")),
            "{finance_article_image_url}": image_url,
        }

        for key, val in replacements.items():
            template = template.replace(key, val)
    except Exception as e:
        print("Top article error:", e)

    # Business abstracts
    for i in range(1, 29):
        try:
            card = cards[i]
            title = clean(card.get("title", "Sem conteúdo"))
            abstract = clean(card.get("abstract", "Sem conteúdo"))
            pub = iso_to_filetime(card.get("publishedDateTime", ""))
            lastmod = iso_to_filetime(card.get("lastModifiedDateTime", ""))
            provider = clean(card.get("provider", {}).get("name", "MSN"))

            template = template.replace(f"{{business_abstract_{i}}}", abstract)
            template = template.replace(f"{{business_title_{i}}}", title)
            template = template.replace(f"{{date_business_article_{i}}}", pub)
            template = template.replace(f"{{last_modified_article_{i}}}", lastmod)
            template = template.replace(f"{{msn_article_provider_{i}}}", provider)
        except IndexError:
            template = template.replace(f"{{business_abstract_{i}}}", "Sem conteúdo")
            template = template.replace(f"{{business_title_{i}}}", "Sem título")
            template = template.replace(f"{{date_business_article_{i}}}", "0")
            template = template.replace(f"{{last_modified_article_{i}}}", "0")
            template = template.replace(f"{{msn_article_provider_{i}}}", "MSN")

    # Money articles
    for i in range(1, 16):
        idx = i + 28
        try:
            card = cards[idx]
            title = clean(card.get("title", "Sem conteúdo"))
            pub = iso_to_filetime(card.get("publishedDateTime", ""))
            provider = clean(card.get("provider", {}).get("name", "MSN"))

            template = template.replace(f"{{money_article{i}}}", title)
            template = template.replace(f"{{date_money_article_{i}}}", pub)
            template = template.replace(f"{{money_provider_{i}}}", provider)
            template = template.replace(f"{{published_{i}}}", pub)
        except IndexError:
            template = template.replace(f"{{money_article{i}}}", "Sem conteúdo")
            template = template.replace(f"{{date_money_article_{i}}}", "0")
            template = template.replace(f"{{money_provider_{i}}}", "MSN")
            template = template.replace(f"{{published_{i}}}", "0")

    # Updated times
    for i in range(1, 3):
        try:
            updated = iso_to_filetime(cards[i].get("lastModifiedDateTime", ""))
        except IndexError:
            updated = "0"
        template = template.replace(f"{{updated_{i}}}", updated)

    try:
        allnews_mod = iso_to_filetime(cards[0].get("lastModifiedDateTime", ""))
    except:
        allnews_mod = "0"
    template = template.replace("{last_modified_allnews}", allnews_mod)

    return Response(template, mimetype='application/json')

MSN_FINANCE_FEED_URL = (
    "https://assets.msn.com/service/MSN/Feed/me?$top=30&DisableTypeSerialization=true"
    "&activityId=87DF52CC-44F1-410E-A0DF-100FD91AC9F1"
    "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
    "&cm={lang}&contentType=article,video,slideshow&it=web"
    "&ocid=finance-verthp-feeds&query=finance_latest&queryType=myfeed"
    "&responseSchema=cardview&scn=ANON&timeOut=2000&user=m-31438E9A21C9613A37BC9B2C209E6070&wrapodata=false"
)

MSN_VIDEO_FEED_URL = (
    "https://assets.msn.com/service/MSN/Feed/me?$top=30&DisableTypeSerialization=true"
    "&activityId=87DF52CC-44F1-410E-A0DF-100FD91AC9F1"
    "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
    "&cm={lang}&contentType=video&it=web"
    "&ocid=finance-verthp-feeds&query=finance_latest&queryType=myfeed"
    "&responseSchema=cardview&scn=ANON&timeOut=2000&user=m-31438E9A21C9613A37BC9B2C209E6070&wrapodata=false"
)

@app.route("/cg/v7/<lang>/Finance/Today.js")
def finance_today3(lang):
    import requests
    from flask import jsonify
    from datetime import datetime, timedelta
    import uuid
    import random

    def legacy_utctime(minutes_offset=0):
        epoch = datetime(1, 1, 1)
        now = datetime.utcnow() + timedelta(minutes=minutes_offset)
        ticks = int((now - epoch).total_seconds() * 10**7)
        return ticks

    article_url = MSN_FINANCE_FEED_URL.format(lang=lang)
    video_url = MSN_VIDEO_FEED_URL.format(lang=lang)

    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0"
    }

    try:
        # Fetch articles
        resp_articles = requests.get(article_url, headers=headers, timeout=5, verify=False)
        resp_articles.raise_for_status()
        article_data = resp_articles.json()
        articles = article_data.get("subCards", [])

        # Fetch videos
        resp_videos = requests.get(video_url, headers=headers, timeout=5, verify=False)
        resp_videos.raise_for_status()
        video_data = resp_videos.json()
        videos = video_data.get("subCards", [])

        result = {"clusters": []}
        now_ticks = legacy_utctime()

        # 1. Hero Section (first article)
        if articles:
            a = articles[0]
            hero = {
                "hero": {
                    "content": {
                        "abstract": a.get("abstract", ""),
                        "headline": a.get("title", ""),
                        "publicationDate": {
                            "published": {
                                "utcoffset": -180,
                                "utctime": legacy_utctime()
                            }
                        },
                        "source": {
                            "favicon": a.get("provider", {}).get("logoUrl", ""),
                            "name": a.get("provider", {}).get("name", "")
                        }
                    },
                    "destination": f"//application/view?entitytype=article&pageId=0&contentId={random.randint(100000000, 999999999)}",
                    "heroImage": {
                        "anchorPoint": "Right",
                        "headerFont": "Light",
                        "image": {
                            "altText": a.get("title", ""),
                            "caption": a.get("abstract", ""),
                            "images": [
                                {
                                    "height": a.get("images", [{}])[0].get("height", 768),
                                    "name": "original",
                                    "url": a.get("images", [{}])[0].get("url", "/FREData/market_en-US/HeroImage.jpg"),
                                    "width": a.get("images", [{}])[0].get("width", 1190)
                                },
                                {
                                    "height": 150,
                                    "name": "semanticZoom",
                                    "url": "http://blu.stb.s-msn.com/usappex/i/default_sem_zoom.jpg",
                                    "width": 310
                                }
                            ]
                        }
                    }
                },
                "lastModified": {
                    "utctime": now_ticks
                },
                "type": "Hero"
            }
            result["clusters"].append(hero)

        # 2. EntityList: Articles
        entity_articles = []
        for i, a in enumerate(articles[1:17]):
            entity_articles.append({
                "content": {
                    "abstract": a.get("abstract", ""),
                    "headline": a.get("title", ""),
                    "publicationDate": {
                        "published": {
                            "utcoffset": -180,
                            "utctime": legacy_utctime(-i * 10)
                        }
                    },
                    "source": {
                        "name": a.get("provider", {}).get("name", "")
                    }
                },
                "destination": f"//application/view?entitytype=article&pageId=0&contentId={random.randint(100000000, 999999999)}",
                "templateClass": "A"
            })

        result["clusters"].append({
            "entityList": {
                "categoryName": "Top Stories",
                "collectionId": "rt_Business",
                "entities": entity_articles
            },
            "lastModified": {
                "utctime": now_ticks
            },
            "type": "EntityList"
        })

        # 3. EntityList: Real MSN Videos
        entity_videos = []
        for i, v in enumerate(videos[:26]):
            entity_videos.append({
                "content": {
                    "abstract": v.get("abstract", ""),
                    "headline": v.get("title", ""),
                    "publicationDate": {
                        "published": {
                            "utcoffset": -180,
                            "utctime": legacy_utctime(-i * 7)
                        }
                    },
                    "source": {
                        "favicon": v.get("provider", {}).get("logoUrl", ""),
                        "name": v.get("provider", {}).get("name", "")
                    }
                },
                "destination": f"//application/view?entitytype=video&contentId={uuid.uuid4()}",
                "image": {
                    "altText": v.get("title", ""),
                    "caption": v.get("abstract", ""),
                    "images": [
                        {
                            "height": v.get("images", [{}])[0].get("height", 432),
                            "name": "original",
                            "url": v.get("images", [{}])[0].get("url", ""),
                            "width": v.get("images", [{}])[0].get("width", 768)
                        },
                        {
                            "height": 86,
                            "name": "lowRes",
                            "url": "http://blu.stb.s-msn.com/usappex/i/default_video_thumb.jpg",
                            "width": 154
                        }
                    ]
                },
                "templateClass": "V1"
            })

        result["clusters"].append({
            "entityList": {
                "categoryName": "Featured",
                "collectionId": "videos",
                "entities": entity_videos
            },
            "lastModified": {
                "utctime": now_ticks
            },
            "type": "EntityList"
        })

        result["lastModified"] = {"utctime": now_ticks}
        result["version"] = 1

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route("/cg/v7/<lang>/Finance/VideosPano.js")
def finance_videos_pano(lang):
    import requests
    from flask import jsonify
    from datetime import datetime, timedelta
    import uuid

    def legacy_utctime(minutes_offset=0):
        epoch = datetime(1, 1, 1)
        now = datetime.utcnow() + timedelta(minutes=minutes_offset)
        ticks = int((now - epoch).total_seconds() * 10**7)
        return ticks

    video_url = MSN_VIDEO_FEED_URL.format(lang=lang)
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0"
    }

    try:
        # Fetch videos from MSN
        resp = requests.get(video_url, headers=headers, timeout=5, verify=False)
        resp.raise_for_status()
        video_data = resp.json()
        videos = video_data.get("subCards", [])

        now_ticks = legacy_utctime()
        pano_cluster = {
            "type": "EntityList",
            "entityList": {
                "categoryName": "Top Stories",
                "collectionId": "rt_Business",
                "entities": []
            },
            "lastModified": {
                "utctime": now_ticks
            }
        }

        for i, v in enumerate(videos[:8]):
            pano_cluster["entityList"]["entities"].append({
                "content": {
                    "headline": v.get("title", ""),
                    "abstract": v.get("abstract", ""),
                    "publicationDate": {
                        "published": {
                            "utcoffset": -180,
                            "utctime": legacy_utctime(-i * 6)
                        }
                    },
                    "source": {
                        "favicon": v.get("provider", {}).get("logoUrl", ""),
                        "name": v.get("provider", {}).get("name", "")
                    }
                },
                "destination": f"//application/view?entitytype=video&contentId={uuid.uuid4()}",
                "image": {
                    "altText": v.get("title", ""),
                    "caption": v.get("abstract", ""),
                    "images": [
                        {
                            "height": v.get("images", [{}])[0].get("height", 432),
                            "name": "original",
                            "url": v.get("images", [{}])[0].get("url", ""),
                            "width": v.get("images", [{}])[0].get("width", 768)
                        },
                        {
                            "height": 86,
                            "name": "lowRes",
                            "url": "http://blu.stb.s-msn.com/usappex/i/default_video_thumb.jpg",
                            "width": 154
                        }
                    ]
                },
                "templateClass": "V1"
            })

        return jsonify(pano_cluster)

    except Exception as e:
        return jsonify({"error": str(e)}), 500    


def load_travel_interest_ids(filename=TRAVEL_INTERESTS_FILE):
    ids = {}
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return ids
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or ',' not in line:
                continue
            lang, interest_id = line.split(",", 1)
            lang = lang.strip().lower()
            interest_id = interest_id.strip()
            if lang and interest_id:
                ids[lang] = interest_id
    return ids

def get_interest_id_for_lang(lang_code, ids):
    lang_code = lang_code.lower()
    if lang_code in ids:
        return lang_code, ids[lang_code]

    base_lang = lang_code[:2]
    for key in ids:
        if key.startswith(base_lang):
            return key, ids[key]

    # fallback to en-us
    if "en-us" in ids:
        return "en-us", ids["en-us"]

    # fallback to first available or None
    if ids:
        first_lang = list(ids.keys())[0]
        return first_lang, ids[first_lang]

    return None, None

MSN_TRAVEL_URL_TEMPLATE = (
    "https://assets.msn.com/service/MSN/Feed?$top=30&DisableTypeSerialization=true"
    "&activityId=6E11FB55-561D-4076-90D8-E3F145EC94D9"
    "&apikey=8RwD77wJgNQmmVBdGmZsK6vvPCrG58iRCQRoPsE4JJ"
    "&cipenabled=false&cm={lang}&contentType=article,video,slideshow,webcontent"
    "&ids={interest_id}&infopaneCount=10&it=web"
    "&ocid=travel-verthp-feeds&queryType=myfeed"
    "&responseSchema=cardview&scn=ANON&timeOut=1000&user=m-31438E9A21C9613A37BC9B2C209E6070&wrapodata=false"
)

def translate_text(text, target_lang):
    # DeepTranslator expects ISO 639-1 codes without region (e.g., 'pt', 'fr', 'es')
    lang_code = target_lang.split('-')[0]
    if lang_code == "en":
        # No translation needed
        return text
    try:
        translated = GoogleTranslator(source='auto', target=lang_code).translate(text)
        return translated
    except Exception as e:
        print(f"Translation error: {e}")
        return text

def create_tiles_xml(image_url, text1, lang):
    # Translate text if needed
    translated_text = translate_text(text1, lang)

    tile = ET.Element("tile")
    visual = ET.SubElement(tile, "visual", version="2", lang=lang)

    # Small tile
    binding_150 = ET.SubElement(visual, "binding", template="TileSquare150x150PeekImageAndText04")
    ET.SubElement(binding_150, "image", id="1", src=image_url, alt="")
    ET.SubElement(binding_150, "text", id="1").text = translated_text

    # Wide tile
    binding_wide = ET.SubElement(visual, "binding", template="TileWide310x150ImageAndText01")
    ET.SubElement(binding_wide, "image", id="1", src=image_url, alt="")
    ET.SubElement(binding_wide, "text", id="1").text = translated_text

    # Large tile
    binding_310 = ET.SubElement(visual, "binding", template="TileSquare310x310ImageAndTextOverlay01")
    ET.SubElement(binding_310, "image", id="1", src=image_url, alt="")
    ET.SubElement(binding_310, "text", id="1").text = translated_text

    return ET.tostring(tile, encoding="utf-8", xml_declaration=True)

@app.route("/api/livetile.xml")
def travel_tile():
    language = request.args.get("language", "en-us").lower()
    interest_ids = load_travel_interest_ids()

    matched_lang, interest_id = get_interest_id_for_lang(language, interest_ids)
    if not interest_id:
        return Response("<tile></tile>", mimetype="application/xml")

    url = MSN_TRAVEL_URL_TEMPLATE.format(lang=matched_lang, interest_id=interest_id)

    try:
        resp = requests.get(url, verify=False, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        subcards = data.get("subCards", [])
        for parent_card in subcards:
            nested_cards = parent_card.get("subCards", [])
            for card in nested_cards:
                title = card.get("title", "").strip()
                if not title:
                    continue

                images = card.get("images", [])
                for image in images:
                    img_url = image.get("url", "")
                    if img_url:
                        xml_data = create_tiles_xml(img_url, title, matched_lang)
                        return Response(xml_data, mimetype="application/xml")

        # Fallback if no suitable card found
        return Response("<tile></tile>", mimetype="application/xml")

    except Exception as e:
        print("Error:", e)
        return Response("<tile></tile>", mimetype="application/xml")


MSN_FINANCE_URL_TEMPLATE = (
    "https://assets.msn.com/service/MSN/Feed/me?$top=30&DisableTypeSerialization=true"
    "&activityId=87DF52CC-44F1-410E-A0DF-100FD91AC9F1"
    "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
    "&cm={lang}&contentType=article,video,slideshow&it=web"
    "&ocid=finance-verthp-feeds&query=finance_latest&queryType=myfeed"
    "&responseSchema=cardview&scn=ANON&timeOut=2000&user=m-31438E9A21C9613A37BC9B2C209E6070&wrapodata=false"
)

 

def create_tile_xmls(image_url, text1, lang="pt-br"):
    tile = ET.Element("tile")
    visual = ET.SubElement(tile, "visual", version="2", lang=lang)

    # Small tile 150x150
    binding_150 = ET.SubElement(visual, "binding", template="TileSquare150x150PeekImageAndText04")
    ET.SubElement(binding_150, "image", id="1", src=image_url, alt="")
    ET.SubElement(binding_150, "text", id="1").text = text1

    # Wide tile 310x150
    binding_wide = ET.SubElement(visual, "binding", template="TileWide310x150ImageAndText01")
    ET.SubElement(binding_wide, "image", id="1", src=image_url, alt="")
    ET.SubElement(binding_wide, "text", id="1").text = text1

    # Large tile 310x310
    binding_310 = ET.SubElement(visual, "binding", template="TileSquare310x310ImageAndText01")
    ET.SubElement(binding_310, "image", id="1", src=image_url, alt="")
    ET.SubElement(binding_310, "text", id="1").text = text1

    return ET.tostring(tile, encoding="utf-8", xml_declaration=True)

@app.route("/cgtile/v1/<lang>/Finance/Today.xml")
def finance_tile(lang):
    try:
        url = MSN_FINANCE_URL_TEMPLATE.format(lang=lang)
        resp = requests.get(url, verify=False, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        subcards = data.get("subCards", [])
        if subcards:
            for card in subcards:
                title = card.get("title", "").strip()
                if not title:
                    continue

                img_url = ""
                images = card.get("images", [])
                for image in images:
                    raw_url = image.get("url", "")
                    if raw_url:
                        if raw_url.startswith("http"):
                            img_url = raw_url
                        else:
                            img_url = f"https://img-s-msn-com.akamaized.net{raw_url}"
                        break

                if img_url:
                    print("Title:", title)
                    print("Image URL:", img_url)
                    xml_data = create_tile_xmls(img_url, title, lang)
                    return Response(xml_data, content_type="application/xml; charset=utf-8")

        return Response(
            "<tile><visual><binding template='TileWide310x150Text01'><text id='1'>No items found</text></binding></visual></tile>",
            content_type="application/xml; charset=utf-8"
        )

    except Exception as e:
        error_xml = f"<tile><visual><binding template='TileWide310x150Text01'><text id='1'>Erro: {str(e)}</text></binding></visual></tile>"
        return Response(error_xml, content_type="application/xml; charset=utf-8")


@app.route('/<lang>/x8/feeds/1.1/Tile-Games')
def tile_games(lang):
    xml_content = '''<?xml version="1.0" encoding="utf-8"?>
<title>
<visual lang="ar-EG">
<binding template="TileSquarePeekImageAndText01">
<image id="1" src=""/>
<text id="1"/>
<text id="2"/>
<text id="3"/>
<text id="4"/>
</binding>
<binding template="TileWidePeekImage01">
<image id="1" src=""/>
<text id="1"/>
<text id="2"/>
</binding>
</visual>
</title>'''
    return Response(xml_content, mimetype='application/xml')

# Get the directory where the script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Function to serve XML from the script's folder
def serve_xml_for_category(category, filename):
    file_path = os.path.join(BASE_DIR, category, filename)
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        xml_str = ET.tostring(root, encoding='utf-8', method='xml')
        return Response(xml_str, content_type='application/xml')
    except FileNotFoundError:
        return Response(f"<error>File not found: {file_path}</error>", content_type='application/xml'), 404
    except ET.ParseError:
        return Response("<error>Invalid XML format</error>", content_type='application/xml'), 500


# Dynamic routes using <lang>
# Dynamic routes using <lang>
@app.route("/<lang>/X8/Feeds/1.1/Spotlight-Games")
def serve_spot_games(lang):
    return serve_xml_for_category("games", "Spotlight-Games.xml")

@app.route("/<lang>/X8/Feeds/1.1/Featured-PCGames")
def serve_pc_games(lang):
    return serve_xml_for_category("games", "Featured-PCGames.xml")

@app.route("/<lang>/X8/Feeds/1.1/Featured-XboxGames")
def serve_featured_xboxgames(lang):
    return serve_xml_for_category("games", "Featured-XboxGames.xml")

@app.route("/<lang>/X8/Feeds/1.0/Spotlight-Games")
def serve_spot_games_v1(lang):
    return serve_xml_for_category("games", "Spotlight-Games.xml")

@app.route("/<lang>/X8/Feeds/1.0/Featured-PCGames")
def serve_pc_games_v1(lang):
    return serve_xml_for_category("games", "Featured-PCGames.xml")

@app.route("/<lang>/X8/Feeds/1.0/Featured-XboxGames")
def serve_featured_xboxgames_v1(lang):
    return serve_xml_for_category("games", "Featured-XboxGames.xml")

def load_interest_idss(langcode):
    langcode = langcode.lower()
    try:
        with open("msnsportsids.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue  # skip empty or comment lines
                parts = line.split(",")
                if len(parts) == 2 and parts[0].lower() == langcode and parts[1].startswith("Y_"):
                    return parts[1]
    except FileNotFoundError:
        pass
    # fallback default  
    return "Y_b09e3e40-000d-454d-87ef-96631d7c9e7c"

def fetch_msn_sports_json(interest_id, langcode):
    url = "https://assets.msn.com/service/news/feed"
    params = {
        "activityId": "791903AE-0A52-46F5-9EC1-4ABBA381ACEA",
        "apikey": "kO1dI4ptCTTylLkPL1ZTHYP8JhLKb8mRDoA5yotmNJ",
        "cm": langcode,
        "contentType": "article",
        "ids": interest_id,
        "infopaneCount": 0,
        "it": "web",
        "market": langcode,
        "ocid": "sports-vertical-landing",
        "queryType": "myFeed",
        "scn": "ANON",
        "skip": 0,
        "timeOut": 3000,
        "top": 8,
        "user": "m-31438E9A21C9613A37BC9B2C209E6070"
    }
    r = requests.get(url, params=params, verify=False)
    r.raise_for_status()
    return r.json()

def get_first_article_info(json_data, langcode):
    def extract_article(card):
        if card.get("type") == "article":
            title = card.get("title", "Notícia")
            images = card.get("images", [])
            image_url = ""
            if images and images[0].get("url"):
                image_url = images[0]["url"]
            if image_url:
                if langcode.lower() != "en-us":
                    try:
                        title = GoogleTranslator(source='auto', target=langcode).translate(title)
                    except Exception:
                        pass
                return title, image_url
        return None

    # Look directly in "value"
    for card in json_data.get("value", []):
        # First check the main card
        result = extract_article(card)
        if result:
            return result
        # Then check subCards if they exist
        for subcard in card.get("subCards", []):
            result = extract_article(subcard)
            if result:
                return result

    return "Sem notícias", "" 

@app.route("/cgtile/v1/<langcode>/Sports/Today.xml")
def sports_tile(langcode):
    langcode = langcode.lower()
    interest_id = load_interest_idss(langcode)
    if not interest_id:
        interest_id = load_interest_idss("en-us")
        langcode = "en-us"

    try:
        json_data = fetch_msn_sports_json(interest_id, langcode)
        title, image_url = get_first_article_info(json_data, langcode)

        # Escape for XML (not URL)
        escaped_url = escape(image_url)
        escaped_title = escape(title)

        tile = f'''<tile>
<visual version="2" lang="{langcode}">
  <binding template="TileSquare150x150PeekImageAndText04" fallback="TileSquarePeekImageAndText04">
    <image id="1" src="{escaped_url}" alt=""/>
    <text id="1">{escaped_title}</text>
  </binding>
  <binding template="TileWide310x150ImageAndText01" fallback="TileWideImageAndText01">
    <image id="1" src="{escaped_url}" alt=""/>
    <text id="1">{escaped_title}</text>
  </binding>
  <binding template="TileSquare310x310ImageAndText01">
    <image id="1" src="{escaped_url}" alt=""/>
    <text id="1">{escaped_title}</text>
  </binding>
</visual>
</tile>'''
        return Response(tile, mimetype="application/xml")
    except Exception as e:
        return Response(f"<error>{escape(str(e))}</error>", mimetype="application/xml")


@app.route('/cg/v7/<lang>/Finance/Today.js')
def finance_todayS(lang):
    template_path = os.path.join(JSON_FOLDER, 'EditorialNewsDataProvider.json')
    if not os.path.exists(template_path):
        return abort(404, 'today.json not found')

    with open(template_path, 'r', encoding='utf-8') as f:
        template = f.read()

    def clean(text):
        if not text:
            return ''
        text = re.sub(r'<[^>]*>', '', text)
        return text.replace('"', '\\"').strip()  # Escape double quotes

    def iso_to_filetime(iso_string):
        try:
            dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
            filetime = int((dt - datetime(1601, 1, 1, tzinfo=timezone.utc)).total_seconds() * 10**7)
            return str(filetime)
        except Exception:
            return "0"

    def fetch_all_cards(api_url, max_pages=2):
        cards = []
        next_url = api_url
        for _ in range(max_pages):
            try:
                res = requests.get(next_url, timeout=5, verify=False)
                res.raise_for_status()
                data = res.json()
                cards.extend(data.get("subCards", []))
                next_url = data.get("nextPageUrl")
                if not next_url:
                    break
            except Exception as e:
                print("MSN API error:", e)
                break
        return cards

    MSN_API_URL = (
        "https://assets.msn.com/service/MSN/Feed/me"
        "?$top=30&DisableTypeSerialization=true"
        "&activityId=53E85FDC-769C-47FD-88A6-130B93B8EE7D"
        "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
        f"&cm={lang}&contentType=article&it=web"
        "&query=finance_latest&queryType=myfeed"
        "&responseSchema=cardview&scn=ANON"
        "&timeOut=2000"
        "&user=m-31438E9A21C9613A37BC9B2C209E6070"
        "&wrapodata=false"
    )

    cards = fetch_all_cards(MSN_API_URL)

    try:
        top = cards[0]
        image_url = ""
        if top.get("images"):
            image_url = top["images"][0].get("url", "")
        image_url = image_url.replace("https://", "http://") if image_url else "http://i.ibb.co/VpPvLGJC/Hero-Image.jpg"

        replacements = {
            "{first_finance_article}": clean(top.get("title")),
            "{finance_article_title}": clean(top.get("abstract")),
            "{favicon_url}": top.get("faviconUrl", "https://assets.msn.com/favicon.ico"),
            "{provider_name}": clean(top.get("providerName", "MSN Finance")),
            "{attribution}": clean(top.get("attribution", "MSN")),
            "{published_first_finance_article}": iso_to_filetime(top.get("publishedDateTime", "")),
            "{last_modified_final_article}": iso_to_filetime(top.get("lastModifiedDateTime", "")),
            "{last_modified_entity_1}": iso_to_filetime(top.get("lastModifiedDateTime", "")),
            "{finance_article_image_url}": image_url,
        }

        for key, val in replacements.items():
            template = template.replace(key, val)
    except Exception as e:
        print("Top article error:", e)

    # Business abstracts
    for i in range(1, 29):
        try:
            card = cards[i]
            title = clean(card.get("title", "Sem conteúdo"))
            abstract = clean(card.get("abstract", "Sem conteúdo"))
            pub = iso_to_filetime(card.get("publishedDateTime", ""))
            lastmod = iso_to_filetime(card.get("lastModifiedDateTime", ""))
            provider = clean(card.get("provider", {}).get("name", "MSN"))

            template = template.replace(f"{{business_abstract_{i}}}", abstract)
            template = template.replace(f"{{business_title_{i}}}", title)
            template = template.replace(f"{{date_business_article_{i}}}", pub)
            template = template.replace(f"{{last_modified_article_{i}}}", lastmod)
            template = template.replace(f"{{msn_article_provider_{i}}}", provider)
        except IndexError:
            template = template.replace(f"{{business_abstract_{i}}}", "Sem conteúdo")
            template = template.replace(f"{{business_title_{i}}}", "Sem título")
            template = template.replace(f"{{date_business_article_{i}}}", "0")
            template = template.replace(f"{{last_modified_article_{i}}}", "0")
            template = template.replace(f"{{msn_article_provider_{i}}}", "MSN")

    # Money articles
    for i in range(1, 16):
        idx = i + 28
        try:
            card = cards[idx]
            title = clean(card.get("title", "Sem conteúdo"))
            pub = iso_to_filetime(card.get("publishedDateTime", ""))
            provider = clean(card.get("provider", {}).get("name", "MSN"))

            template = template.replace(f"{{money_article{i}}}", title)
            template = template.replace(f"{{date_money_article_{i}}}", pub)
            template = template.replace(f"{{money_provider_{i}}}", provider)
            template = template.replace(f"{{published_{i}}}", pub)
        except IndexError:
            template = template.replace(f"{{money_article{i}}}", "Sem conteúdo")
            template = template.replace(f"{{date_money_article_{i}}}", "0")
            template = template.replace(f"{{money_provider_{i}}}", "MSN")
            template = template.replace(f"{{published_{i}}}", "0")

    # Updated times
    for i in range(1, 3):
        try:
            updated = iso_to_filetime(cards[i].get("lastModifiedDateTime", ""))
        except IndexError:
            updated = "0"
        template = template.replace(f"{{updated_{i}}}", updated)

    try:
        allnews_mod = iso_to_filetime(cards[0].get("lastModifiedDateTime", ""))
    except:
        allnews_mod = "0"
    template = template.replace("{last_modified_allnews}", allnews_mod)

    return Response(template, mimetype='application/json')


MSN_API_URL = (
    "https://api.msn.com/news/feed/pages/fullchannelpage"
    "?activityId=A45526AB-1F8B-4BD4-AF5B-97DCDA1E87D4"
    "&timeOut=2000&scn=ANON"
    "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
)

HEADERS = {
    "Accept-Language": "en-US,en;q=0.8",
    "User-Agent": "Mozilla/5.0",
}


def translate(text, target_lang):
    try:
        return GoogleTranslator(source='auto', target=target_lang).translate(text)
    except Exception:
        return text  # fallback to original if translation fails


@app.route("/market.svc/BingNews")
def bing_news_proxy():
    lang = request.args.get("mkt", "en-us")
    target_lang = lang.split("-")[0]

    # Optional: custom skip/page
    skip = int(request.args.get("q3", "0")) or 0
    provider_id = request.args.get("q5", "rt_Business")

    # Call MSN API
    msn_response = requests.get(
        f"{MSN_API_URL}&cm=en-us&User=m-auto&newsSkip={skip}&ProviderId=AA12FxPm&$skip={skip // 12}",
        headers=HEADERS,
        verify=False,
    )

    if not msn_response.ok:
        return jsonify({"error": "Failed to fetch MSN feed"}), 500

    data = msn_response.json()
    cards = data.get("sections", [])[0].get("cards", [])
    translated_articles = []

    for card in cards:
        if card["type"] != "ProviderFeed":
            continue

        for article in card.get("subCards", []):
            if article.get("type") != "article":
                continue

            translated_articles.append({
                "ArticleUrl": article.get("url"),
                "PublishTime": article.get("publishedDateTime"),
                "Source": article.get("provider", {}).get("name"),
                "Title": translate(article.get("title", ""), target_lang),
                "Snippet": translate(article.get("abstract", ""), target_lang),
                "Thumbnail": {
                    "Url": article.get("images", [{}])[0].get("url"),
                    "Width": article.get("images", [{}])[0].get("width"),
                    "Height": article.get("images", [{}])[0].get("height"),
                },
                "ProviderLogoUrl": article.get("provider", {}).get("logoUrl"),
            })

    return jsonify(translated_articles)


RAPIDAPI_KEY = '418f1fd6a2msh1a253987299da78p1435d3jsndca076c22050'
RAPIDAPI_HOST = 'morning-star.p.rapidapi.com'

@app.route('/Market.svc/Autocomplete')
def autocomplete():
    query = request.args.get('q', '')
    locale = request.args.get('locale', 'en-US')
    count = int(request.args.get('count', 5))

    # Map pt:br or en:us to RapidAPI-compatible locale if needed (not used directly)
    url = "https://morning-star.p.rapidapi.com/market/v2/auto-complete"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST
    }
    params = {
        "q": query
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        return jsonify({"error": "Failed to fetch autocomplete suggestions"}), 502

    try:
        data = response.json()
        results = data.get("results", [])
    except Exception:
        return jsonify({"error": "Invalid JSON response"}), 500

    suggestions = []
    for item in results[:count]:
        suggestions.append({
            "Symbol": item.get("ticker", "N/A"),
            "Title": item.get("name", "Unnamed"),
            "Subtitle": item.get("exchange", ""),
            "Comment": item.get("type", ""),
            "Icon": "",  # Optionally map to a logo or sector icon
            "value": item.get("ticker", ""),
            "displayedText": f"{item.get('ticker', '')} {item.get('name', '')}"
        })

    return jsonify(suggestions)


# Map categories to yfinance tickers
BOND_TICKERS = {
    "1-Month T-Bill": "^IRX",
    "10-Year T-Note": "^TNX",
    "30-Year T-Bond": "^TYX"
}

CMDT_TICKERS = {
    "Gold": "GC=F",
    "Silver": "SI=F",
    "Crude oil": "CL=F",
    "Brent crude": "BZ=F",
    "Natural gas": "NG=F"
}

CURRENCY_PAIRS = {
    "USD": "USD=X",
    "EUR": "EURUSD=X",
    "JPY": "JPY=X",
    "GBP": "GBPUSD=X",
    "CAD": "CAD=X",
    "BRL": "BRL=X"
}

WMD_TICKERS = {
    "Dow Jones": "^DJI",
    "S&P 500": "^GSPC",
    "NASDAQ": "^IXIC",
    "FTSE 100": "^FTSE",
    "DAX": "^GDAXI",
    "CAC 40": "^FCHI",
    "Nikkei 225": "^N225",
    "Hang Seng": "^HSI",
    "BSE Sensex": "^BSESN",
    "S&P/ASX 200": "^AXJO"
}


def get_quote(ticker):
    try:
        t = yf.Ticker(ticker)
        d = t.history(period="1d")
        if d.empty:
            return None
        last = d['Close'].iloc[-1]
        prev = d['Close'].iloc[-2] if len(d) > 1 else last
        ch = round(last - prev, 2)
        pct = round((ch / prev) * 100, 4) if prev else 0
        return {"lp": round(last, 2), "ch": ch, "chp": pct}
    except Exception as e:
        return None


@app.route("/Market.svc/TodayCCBWR")
def today_ccbwr():
    localcurrency = request.args.get("localcurrency", "USD").upper()
    localizeFor = request.args.get("localizeFor", "en-US")

    # Commodities
    cmdts = []
    for name, ticker in CMDT_TICKERS.items():
        q = get_quote(ticker)
        if q:
            cmdts.append({
                "An": name,
                "Dn": name,
                "Lp": q["lp"],
                "C": q["ch"],
                "Cp": q["chp"],
                "St": "3",
                "T": ticker
            })

    # Bonds
    bonds = []
    for name, ticker in BOND_TICKERS.items():
        q = get_quote(ticker)
        if q:
            bonds.append({
                "Dn": name,
                "Lm": q["lp"],
                "Lw": q["lp"],  # Dummy
                "Ly": q["lp"],  # Dummy
                "Y": q["lp"],
                "YPct": q["chp"],
                "Yes": round(q["lp"] - q["ch"], 2)
            })

    # Currencies
    curs = []
    for name, ticker in CURRENCY_PAIRS.items():
        if localcurrency not in ticker and "USD" not in ticker:
            continue
        q = get_quote(ticker)
        if q:
            curs.append({
                "An": name,
                "Rt": q["lp"],
                "Ch": q["ch"],
                "Pc": q["chp"]
            })

    # WMDs
    wmds = []
    for name, ticker in WMD_TICKERS.items():
        q = get_quote(ticker)
        if q:
            wmds.append({
                "nm": name,
                "idx": ticker,
                "lvl": q["lp"],
                "ch": q["ch"],
                "chp": q["chp"],
                "cntry": "Global",
                "opn": 2
            })

    return jsonify({
        "Bnd": [{
            "An": "US Treasury Bond",
            "Dn": "US Treasury Bond",
            "Ert": "242",
            "St": "19",
            "T": "DTRSYYC_USDT",
            "Data": bonds
        }],
        "Cmdt": cmdts,
        "Cur": curs,
        "Wmd": wmds
    })


@app.route('/article/v4/<lang>/Finance/0/Finance<num>.js')
def get_finance_article(lang, num):
    MSN_API_URL = (
        "https://assets.msn.com/service/MSN/Feed/me"
        "?$top=30&DisableTypeSerialization=true"
        "&activityId=53E85FDC-769C-47FD-88A6-130B93B8EE7D"
        "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM"
        f"&cm={lang}&contentType=article&it=web"
        "&query=finance_latest&queryType=myfeed"
        "&responseSchema=cardview&scn=ANON"
        "&timeOut=2000"
        "&user=m-31438E9A21C9613A37BC9B2C209E6070"
        "&wrapodata=false"
    )

    def fetch_cards():
        try:
            res = requests.get(MSN_API_URL, timeout=5, verify=False)
            res.raise_for_status()
            return res.json().get("subCards", [])
        except Exception as e:
            print("Failed to fetch article cards:", e)
            return []

    def escape_html(text):
        return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    def wrap(content):
        return {
            "attributes": {
                "__type": "ContentData:#AppEx.Client.Types.ArticleJson",
                "content": f"<p xmlns=\"http://www.w3.org/1999/xhtml\">{escape_html(content)}</p>"
            },
            "type": "Content"
        }

    def make_article_json(card):
        content_blocks = []
        if card.get("title"):
            content_blocks.append(wrap(card["title"]))
        if card.get("abstract"):
            content_blocks.append(wrap(card["abstract"]))
        if card.get("description"):
            content_blocks.append(wrap(card["description"]))

        image = card.get("images", [{}])[0]
        if image.get("url"):
            content_blocks.append({
                "attributes": {
                    "__type": "InlineImageData:#AppEx.Client.Types.ArticleJson",
                    "image": {
                        "altText": card.get("title", ""),
                        "attribution": card.get("providerName", ""),
                        "caption": card.get("title", ""),
                        "images": [
                            {
                                "height": image.get("height", 315),
                                "name": "original",
                                "url": image.get("url", "").replace("https://", "http://"),
                                "width": image.get("width", 460)
                            },
                            {
                                "height": 63,
                                "name": "lowRes",
                                "url": image.get("thumbnailUrl", "http://appexblu.stb.s-msn.com/usappex/i/placeholder_h63_w92_q20.jpg"),
                                "width": 92
                            }
                        ]
                    },
                    "sizeHint": 2
                },
                "type": "InlineImage"
            })

        metadata = {
            "adInformation": {"ads": []},
            "instrumentationId": "MCT"
        }

        article = {
            "blocks": content_blocks,
            "metadata": metadata,
            "title": {
                "ads": 1,
                "author": f"By {card.get('author', 'MSN')}",
                "byline": f"By {card.get('author', 'MSN')}, {card.get('providerName', 'MSN')}",
                "date": {"utctime": "129990465000000000"},
                "headline": card.get("title", "No Title"),
                "pgCode": "NENUS1X",
                "publisher": {
                    "name": card.get("providerName", "MSN"),
                    "favicon": {
                        "height": 30,
                        "name": "original",
                        "url": card.get("faviconUrl", "http://appexblu.stb.s-msn.com/usappex/i/13/5BA351FF5074FA8F72157BDE791C.png"),
                        "width": 350
                    }
                },
                "style": 2,
                "titleImage": {
                    "attributes": {
                        "__type": "TitleImageData:#AppEx.Client.Types.ArticleJson",
                        "image": {
                            "altText": card.get("title", ""),
                            "attribution": card.get("providerName", ""),
                            "caption": card.get("title", ""),
                            "images": [
                                {
                                    "height": 633,
                                    "name": "original",
                                    "url": image.get("url", "").replace("https://", "http://"),
                                    "width": 950
                                },
                                {
                                    "height": 127,
                                    "name": "lowRes",
                                    "url": " ",
                                    "width": 190
                                }
                            ]
                        },
                        "sizeHint": 2
                    },
                    "type": "TitleImage"
                }
            }
        }
        return article

    try:
        cards = fetch_cards()
        article_index = int(num) - 1
        if article_index < 0 or article_index >= len(cards):
            return abort(404, 'Article not found')
        article_data = make_article_json(cards[article_index])
        return app.response_class(
            json.dumps(article_data, ensure_ascii=False),
            mimetype='application/json'
        )
    except Exception as e:
        print("Error rendering article:", e)
        return abort(500, 'Internal error')
    

@app.route('/appex/DesktopInApp/WorldWeather')
def world_weather():
    unit = request.args.get("unit", "C")
    locale = request.args.get("mkt", "en-US")
    scn = request.args.get("scn", "").lower()
    output = []

    BASE_URL = "https://api.msn.com/weather/overview"
    API_KEY = "j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo"
    APP_ID = "9e21380c-ff19-4c78-b4ea-19558e93a5d3"
    USER_ID = "m-078DE0378ABB6A6F3EDAF62D8BEC6B8D"
    ACTIVITY_ID = "F609AFA7-E664-4F53-91AA-E47AF9DF68C4"
    REGION = "us"

     # Your provided dictionary of cities by region
    city_coordinates = {
        "northamerica": {
            "Toronto, Canada": {"lat": 43.65107, "lon": -79.347015},
            "Juneau, US": {"lat": 58.3019, "lon": -134.4197},
            "Cancún, Mexico": {"lat": 21.1619, "lon": -86.8515},
            "Seattle, US": {"lat": 47.6062, "lon": -122.3321},
            "Chicago, US": {"lat": 41.8781, "lon": -87.6298},
            "San Francisco, US": {"lat": 37.7749, "lon": -122.4194},
            "Mexico City, Mexico": {"lat": 19.4326, "lon": -99.1332},
            "Miami, US": {"lat": 25.7617, "lon": -80.1918},
            "Los Angeles, US": {"lat": 34.0522, "lon": -118.2437},
            "New York, US": {"lat": 40.7128, "lon": -74.0060},
            "Washington DC, US": {"lat": 38.9072, "lon": -77.0369},
            "Vancouver, Canada": {"lat": 49.2827, "lon": -123.1207}
        },
        "africa": {
            "Nairobi, Kenya": {"lat": -1.2921, "lon": 36.8219},
            "Cape Town, South Africa": {"lat": -33.9249, "lon": 18.4241},
            "Cairo, Egypt": {"lat": 30.0444, "lon": 31.2357},
            "Lagos, Nigeria": {"lat": 6.5244, "lon": 3.3792},
            "Addis Ababa, Ethiopia": {"lat": 9.03, "lon": 38.74},
            "Casablanca, Morocco": {"lat": 33.5731, "lon": -7.5898},
            "Durban, South Africa": {"lat": -29.8587, "lon": 31.0218},
            "Victoria Falls, Zimbabwe": {"lat": -17.9243, "lon": 25.8567},
            "Ibadan, Nigeria": {"lat": 7.3775, "lon": 3.9470},
            "Alexandria, Egypt": {"lat": 31.2001, "lon": 29.9187},
            "Kampala, Uganda": {"lat": 0.3476, "lon": 32.5825},
            "Algiers, Algeria": {"lat": 36.7538, "lon": 3.0588}
        },
        "europe": {
            "Berlin, Germany": {"lat": 52.52, "lon": 13.4050},
            "Barcelona, Spain": {"lat": 41.3851, "lon": 2.1734},
            "London, UK": {"lat": 51.5074, "lon": -0.1278},
            "Helsinki, Finland": {"lat": 60.1695, "lon": 24.9354},
            "Athens, Greece": {"lat": 37.9838, "lon": 23.7275},
            "Vienna, Austria": {"lat": 48.2082, "lon": 16.3738},
            "Moscow, Russia": {"lat": 55.7558, "lon": 37.6173},
            "Paris, France": {"lat": 48.8566, "lon": 2.3522},
            "Kyiv, Ukraine": {"lat": 50.4501, "lon": 30.5234},
            "Rome, Italy": {"lat": 41.9028, "lon": 12.4964},
            "Amsterdam, Netherlands": {"lat": 52.3676, "lon": 4.9041},
            "Dublin, Ireland": {"lat": 53.3498, "lon": -6.2603}
        },
        "southamerica": {
            "Santiago, Chile": {"lat": -33.4489, "lon": -70.6693},
            "Brasília, Brazil": {"lat": -15.7942, "lon": -47.8822},
            "Bogotá, Colombia": {"lat": 4.7110, "lon": -74.0721},
            "Lima, Peru": {"lat": -12.0464, "lon": -77.0428},
            "Asunción, Paraguay": {"lat": -25.2637, "lon": -57.5759},
            "Caracas, Venezuela": {"lat": 10.4806, "lon": -66.9036},
            "Buenos Aires, Argentina": {"lat": -34.6037, "lon": -58.3816},
            "Rio de Janeiro, Brazil": {"lat": -22.9068, "lon": -43.1729},
            "Quito, Ecuador": {"lat": -0.1807, "lon": -78.4678},
            "Georgetown, Guyana": {"lat": 6.8013, "lon": -58.1551},
            "Rio Gallegos, Argentina": {"lat": -51.6230, "lon": -69.2168},
            "La Paz, Bolivia": {"lat": -16.5000, "lon": -68.1500}
        },
        "australiapacific": {
            "Brisbane, Australia": {"lat": -27.4698, "lon": 153.0251},
            "Adelaide, Australia": {"lat": -34.9285, "lon": 138.6007},
            "Auckland, New Zealand": {"lat": -36.8485, "lon": 174.7633},
            "Port Moresby, Papua New Guinea": {"lat": -9.4780, "lon": 147.1500},
            "Perth, Australia": {"lat": -31.9505, "lon": 115.8605},
            "Hobart, Australia": {"lat": -42.8821, "lon": 147.3272},
            "Sydney, Australia": {"lat": -33.8688, "lon": 151.2093},
            "Melbourne, Australia": {"lat": -37.8136, "lon": 144.9631},
            "Darwin, Australia": {"lat": -12.4634, "lon": 130.8456},
            "Wellington, New Zealand": {"lat": -41.2865, "lon": 174.7762},
            "Arawa, Papua New Guinea": {"lat": -6.2285, "lon": 155.5660},
            "Suva, Fiji": {"lat": -18.1248, "lon": 178.4501}
        }
    }

    # Use default region if scn is empty or not valid
    if scn not in city_coordinates:
        scn = "northamerica"  # fallback/default

    region_cities = city_coordinates.get(scn, {})
    print(f"[DEBUG] Using region: {scn}, Cities count: {len(region_cities)}")

    for name, coords in region_cities.items():
        try:
            params = {
                "apikey": API_KEY,
                "activityId": ACTIVITY_ID,
                "ocid": "msftweather",
                "cm": locale,
                "it": "web",
                "user": USER_ID,
                "scn": scn,
                "appId": APP_ID,
                "wrapodata": "false",
                "region": REGION,
                "market": locale,
                "locale": locale,
                "units": unit,
                "lat": coords["lat"],
                "lon": coords["lon"]
            }

            resp = requests.get(BASE_URL, params=params, timeout=10)
            print(f"[DEBUG] Fetching {name} | Status: {resp.status_code}")

            if resp.status_code != 200:
                print(f"[WARN] Failed to fetch {name} (status {resp.status_code})")
                continue

            data = resp.json()
            responses = data.get("responses", [])
            if not responses or "weather" not in responses[0]:
                print(f"[WARN] No weather data for {name}")
                continue

            weather = responses[0]["weather"][0]
            current = weather.get("current", {})
            forecast = weather.get("forecast", {}).get("days", [{}])[0].get("hourly", [])
            alerts = weather.get("alerts", [])

            highs = [h.get("temp") for h in forecast if isinstance(h.get("temp"), (int, float))]
            high = max(highs) if highs else 0
            low = min(highs) if highs else 0

            icon_code = current.get("icon", 0)
            icon = str(icon_code)

            weather_resp = {
                "BdiGeneric_BingResponse_1_0": {
                    "AppNS": "AppEx",
                    "Responses": [{
                        "AppNS": "AppEx",
                        "AlertsCount": str(len(alerts)),
                        "Badge": "none",
                        "CurrentConditionProvider": current.get("pvdrCap", ""),
                        "CurrentWeather": {
                            "Caption": current.get("cap", ""),
                            "Icon": f"/s/weather/55x55/{icon}.png",
                            "IconCode": icon,
                            "ProviderCaption": current.get("pvdrCap", current.get("cap", "")),
                            "Temperature": str(int(current.get("temp", 0)))
                        },
                        "ExtractedLocationName": "",
                        "LocationName": name,
                        "TempHigh": str(int(high)),
                        "TempLow": str(int(low)),
                        "TempUnit": unit
                    }]
                }
            }

            output.append({
                "FetchTime": 0,
                "Location": {
                    "Latitude": coords["lat"],
                    "Longitude": coords["lon"],
                    "Name": name
                },
                "WeatherResponse": json.dumps(weather_resp)
            })

        except Exception as e:
            print(f"[ERROR] Exception for {name}: {e}")
            continue

    return jsonify(output)



@app.route('/SkiBeachService.svc/ECVResorts')
def ecv_resorts():
    unit = request.args.get("unit", "C")
    lang = request.args.get("lang", "en-US")
    
    # Mock example
    data = {
        "entities": [
            {
                "ThumbUrl": "https://example.com/whistler.jpg",
                "Name": "Whistler",
                "City": "Whistler",
                "Status": "Open",
                "SkyCode": 29,
                "HighTemp": 2 if unit == "C" else 36,
                "LowTemp": -6 if unit == "C" else 21,
                "Caption": "Mostly Cloudy",
                "NewSnowString": "8",
                "BaseDepth": 150,
                "TopDepth": 200,
                "WindSpeed": "20",
                "OpenTrailsString": "55",
                "OpenLiftsString": "10",
                "group": "Canada"
            }
        ],
        "sorts": [
            { "identifier": "Name", "displayName": "Name" },
            { "identifier": "NewSnow", "displayName": "New Snow" }
        ],
        "groups": [
            { "identifier": "Canada", "count": 1 }
        ],
        "filters": [
            {
                "attribute": "Country",
                "name": "Country",
                "selectionMode": "Single",
                "items": [
                    { "label": "Canada", "value": "Canada", "selected": True },
                    { "label": "USA", "value": "USA", "selected": False }
                ]
            },
            {
                "attribute": "SearchType",
                "name": "SearchType",
                "selectionMode": "Single",
                "items": [
                    { "label": "Nearby", "value": "Nearby", "selected": False },
                    { "label": "All", "value": "All", "selected": True }
                ]
            }
        ]
    }

    return jsonify(data)

 
@app.route('/SkiBeachService.svc/ECVResortsWeather')
def ecv_resorts_weather():
    unit = request.args.get('unit', 'C')

    # Example mock entity
    entities = [{
        "ThumbUrl": "/images/ski/sample.png",
        "Name": "Snowy Peak Resort",
        "City": "Aspen",
        "Status": "Open",  # or "Closed", "WeekendsOnly"
        "SkyCode": "32",
        "HighTemp": "3" if unit == 'C' else "37",
        "LowTemp": "-5" if unit == 'C' else "23",
        "Caption": "Sunny",
        "NewSnowString": "10",
        "BaseDepth": "45",
        "TopDepth": "60",
        "WindSpeed": "15",
        "OpenTrailsString": "12",
        "OpenLiftsString": "6"
    }]

    # Example sort options
    sorts = [{
        "identifier": "Name",
        "name": "Name",
        "sortDirection": "Ascending"
    }]

    # Example group options
    groups = [{
        "identifier": "Open",
        "name": "Open Resorts",
        "count": len(entities)
    }]

    # Example filters
    filters = [
        {
            "attribute": "SearchType",
            "name": "SearchType",
            "selectionMode": "Single",
            "items": [
                {"label": "Nearby", "value": "Nearby", "selected": True},
                {"label": "All", "value": "All", "selected": False}
            ]
        },
        {
            "attribute": "Country",
            "name": "Country",
            "selectionMode": "Single",
            "items": [
                {"label": "United States", "value": "US", "selected": True}
            ]
        }
    ]

    return jsonify({
        "entities": entities,
        "sorts": sorts,
        "groups": groups,
        "filters": filters
    })


@app.route('/th')
def redirect_to_th_bing():
    query_string = request.query_string.decode('utf-8')
    target_url = f'https://th.bing.com/th'
    if query_string:
        target_url += f'?{query_string}'
    return redirect(target_url, code=302)


# Dictionary of condition themes mapped to CSS code
themes = {
    "ClearDayTheme": """
.ClearDayTheme {
    background-color: #FFBC00;
    color: #333333;
}
""",
    "ClearNightTheme": """
.ClearNightTheme {
    background-color: #2D5791;
    color: #FFFFFF;
}
""",
    "CloudyDayTheme": """
.CloudyDayTheme {
    background-color: #F2F2F2;
    color: #333333;
}
""",
    "CloudyNightTheme": """
.CloudyNightTheme {
    background-color: #243146;
    color: #FFFFFF;
}
""",
    "DustDayTheme": """
.DustDayTheme {
    background-color: #FFD27F;
    color: #333333;
}
""",
    "DustNightTheme": """
.DustNightTheme {
    background-color: #52493F;
    color: #FFFFFF;
}
""",
    "FogDayTheme": """
.FogDayTheme {
    background-color: #D6D6D6;
    color: #333333;
}
""",
    "FogNightTheme": """
.FogNightTheme {
    background-color: #4C5C68;
    color: #FFFFFF;
}
""",
    "HazyDayTheme": """
.HazyDayTheme {
    background-color: #F0EAD6;
    color: #333333;
}
""",
    "HazyNightTheme": """
.HazyNightTheme {
    background-color: #3A3F4B;
    color: #FFFFFF;
}
""",
    "MostlyCloudyDayTheme": """
.MostlyCloudyDayTheme {
    background-color: #DDE3E8;
    color: #333333;
}
""",
    "MostlyCloudyNightTheme": """
.MostlyCloudyNightTheme {
    background-color: #36454F;
    color: #FFFFFF;
}
""",
    "PartlyCloudyDayTheme": """
.PartlyCloudyDayTheme {
    background-color: #D0E7FF;
    color: #333333;
}
""",
    "PartlyCloudyNightTheme": """
.PartlyCloudyNightTheme {
    background-color: #2C3E50;
    color: #FFFFFF;
}
""",
    "RainyDayTheme": """
.RainyDayTheme {
    background-color: #A4B0BE;
    color: #333333;
}
""",
    "RainyNightTheme": """
.RainyNightTheme {
    background-color: #34495E;
    color: #FFFFFF;
}
""",
    "SnowyDayTheme": """
.SnowyDayTheme {
    background-color: #FFFFFF;
    color: #333333;
}
""",
    "SnowyNightTheme": """
.SnowyNightTheme {
    background-color: #2C3E50;
    color: #FFFFFF;
}
""",
    "TStormDayTheme": """
.TStormDayTheme {
    background-color: #8395A7;
    color: #333333;
}
""",
    "TStormNightTheme": """
.TStormNightTheme {
    background-color: #1B2631;
    color: #FFFFFF;
}
""",
    "Common": """
.win-searchbox.win-ui-light .win-searchbox-searchSuggestion {
    color: black;
}

.win-searchbox.win-ui-dark .win-searchbox-searchSuggestion {
    color: white;
}
"""
}

def make_css_response(theme_key):
    css = themes.get(theme_key)
    if not css:
        return Response("/* Theme not found */", mimetype="text/css", status=404)
    css += themes.get("Common", "")
    return Response(css, mimetype="text/css")

@app.route('/css/big/default/ClearDayTheme.css')
def css_clearday():
    return make_css_response("ClearDayTheme")

@app.route('/css/big/default/ClearNightTheme.css')
def css_clearnight():
    return make_css_response("ClearNightTheme")

@app.route('/css/big/default/CloudyDayTheme.css')
def css_cloudyday():
    return make_css_response("CloudyDayTheme")

@app.route('/css/big/default/CloudyNightTheme.css')
def css_cloudynight():
    return make_css_response("CloudyNightTheme")

@app.route('/css/big/default/DustDayTheme.css')
def css_dustday():
    return make_css_response("DustDayTheme")

@app.route('/css/big/default/DustNightTheme.css')
def css_dustnight():
    return make_css_response("DustNightTheme")

@app.route('/css/big/default/FogDayTheme.css')
def css_fogday():
    return make_css_response("FogDayTheme")

@app.route('/css/big/default/FogNightTheme.css')
def css_fognight():
    return make_css_response("FogNightTheme")

@app.route('/css/big/default/HazyDayTheme.css')
def css_hazyday():
    return make_css_response("HazyDayTheme")

@app.route('/css/big/default/HazyNightTheme.css')
def css_hazynight():
    return make_css_response("HazyNightTheme")

@app.route('/css/big/default/MostlyCloudyDayTheme.css')
def css_mostlycloudyday():
    return make_css_response("MostlyCloudyDayTheme")

@app.route('/css/big/default/MostlyCloudyNightTheme.css')
def css_mostlycloudynight():
    return make_css_response("MostlyCloudyNightTheme")

@app.route('/css/big/default/PartlyCloudyDayTheme.css')
def css_partlycloudyday():
    return make_css_response("PartlyCloudyDayTheme")

@app.route('/css/big/default/PartlyCloudyNightTheme.css')
def css_partlycloudynight():
    return make_css_response("PartlyCloudyNightTheme")

@app.route('/css/big/default/RainyDayTheme.css')
def css_rainyday():
    return make_css_response("RainyDayTheme")

@app.route('/css/big/default/RainyNightTheme.css')
def css_rainynight():
    return make_css_response("RainyNightTheme")

@app.route('/css/big/default/SnowyDayTheme.css')
def css_snowyday():
    return make_css_response("SnowyDayTheme")

@app.route('/css/big/default/SnowyNightTheme.css')
def css_snowynight():
    return make_css_response("SnowyNightTheme")

@app.route('/css/big/default/TStormDayTheme.css')
def css_tstormday():
    return make_css_response("TStormDayTheme")

@app.route('/css/big/default/TStormNightTheme.css')
def css_tstormnight():
    return make_css_response("TStormNightTheme")

@app.route('/css/big/default/<theme>')
def serve_css(theme):
    # Remove ".css" suffix if present
    if theme.endswith(".css"):
        theme = theme[:-4]

    # Normalize input theme, e.g. clear_day, clearday, ClearDay -> ClearDay
    theme = ''.join(word.capitalize() for word in re.split(r'[-_ ]+', theme))

    # Ensure "Theme" suffix is present for lookup
    if not theme.endswith("Theme"):
        theme += "Theme"

    css = themes.get(theme)
    if not css:
        return Response("/* Theme not found */", mimetype="text/css", status=404)

    css += themes.get("Common", "")
    return Response(css, mimetype="text/css")


RSS_FEEDS = {
    "news": "https://www.windowscentral.com/rss.xml",
    "reviews": "https://www.windowscentral.com/reviews.xml",
    "help": "https://www.windowscentral.com/help.xml",
    "apps": "https://www.windowscentral.com/apps.xml",
    "games": "https://www.windowscentral.com/games/rss.xml",
    "featured": "https://www.windowscentral.com/rss.xml"
}

@app.route("/mobile_app/feed/json")
def wc_feed_json():
    section = request.args.get("section", "news").lower()

    if section not in RSS_FEEDS:
        return jsonify(OrderedDict([
            ("code", 400),
            ("msg", f"Invalid section '{section}'"),
            ("version", 1),
            ("articles", [])
        ])), 400

    feed_url = RSS_FEEDS[section]
    feed = feedparser.parse(feed_url)
    featured_mode = (section == "featured")
    articles = []

    for entry in feed.entries:
        image_url = ""
        if "media_thumbnail" in entry:
            image_url = entry.media_thumbnail[0].get("url", "")
        elif "media_content" in entry:
            image_url = entry.media_content[0].get("url", "")
        elif "enclosures" in entry and entry.enclosures:
            image_url = entry.enclosures[0].get("href", "")

        if not image_url:
            content_html = entry.get("summary", "") or entry.get("description", "")
            soup = BeautifulSoup(content_html, "html.parser")
            img = soup.find("img")
            if img and img.get("src"):
                image_url = img["src"]

        categories = [tag.term for tag in entry.get("tags", [])] if "tags" in entry else []
        tags = []  # leave empty unless you have tags

        article = OrderedDict([
            ("nid", entry.get("id", entry.get("guid", ""))),
            ("permaLink", entry.get("link", "")),
            ("internalLink", entry.get("link", "")),
            ("title", entry.get("title", "")),
            ("author", entry.get("author", entry.get("dc_creator", "Windows Central"))),
            ("published_date", entry.get("published", "")),
            ("modified_date", entry.get("updated", entry.get("published", ""))),
            ("sticky", "false"),
            ("type", section),
            ("categories", categories),
            ("tags", tags),
            ("section", [section]),
            ("featured_image", bool(image_url) if featured_mode else False),
            ("images", [image_url] if image_url else []),
            ("content", entry.get("summary", entry.get("description", ""))),
            ("comment_count", 0),
            ("audio", ""),
            ("comment_server", ""),
            ("comment_threads", [])
        ])

        articles.append(article)

    return jsonify(OrderedDict([
        ("code", 200),
        ("msg", "Success"),
        ("version", 1),
        ("articles", articles)
    ]))

# Browser-like headers
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Referer": "https://finance.yahoo.com/"
}

# Yahoo Finance symbols by region
YAHOO_SYMBOLS = {
    "Americas": [
        ("^DJI", "Dow Jones", "USA", "126.10.!DJI"),
        ("^GSPC", "S&P 500", "USA", "126.10.SPX"),
        ("^IXIC", "NASDAQ", "USA", "126.10.@CCO"),
        ("^RUT", "Russell 2000", "USA", "76.10.!TOMX"),
        ("^GSPTSE", "S&P TSX Composite", "CAN", "127.10.0000"),
        ("^MXX", "IPC", "MEX", "50.10.ME"),
        ("^IPSA", "IPSA", "CHL", "233.10.IPSA"),
    ],
    "Europe, Middle East and Africa": [
        ("^FTSE", "FTSE 100", "GBR", "151.10.UKX"),
        ("^GDAXI", "DAX", "DEU", "213.10.DAX"),
        ("^FCHI", "CAC 40", "FRA", "211.10.PX1"),
        ("^ATX", "ATX", "AUT", "194.10.ATX"),
        ("^BFX", "EURONEXT BEL-20", "BEL", "211.10.BEL20"),
        ("^OMXC20", "OMX Copenhagen 20", "DNK", "173.10.OMXC20"),
        ("^OMXH25", "OMX Helsinki 25", "FIN", "177.10.OMXH25"),
        ("^ASE", "ASE General Index", "GRC", "212.10.GD"),
        ("^ISEQ", "ISEQ overall index", "IRL", "190.10.IEOP"),
        ("FTSEMIB.MI", "FTSE MIB", "ITA", "151.10.FTSEMIB"),
        ("^AEX", "AEX index", "NLD", "211.10.AEX"),
        ("^OBX", "OBX index", "NOR", "175.10.OBX"),
        ("^J200.JO", "FTSE/JSE Top 40 index", "ZAF", "193.10.J200"),
        ("^IBEX", "IBEX 35", "ESP", "198.10.!IBEX"),
        ("^OMXS30", "OMX Stockholm 30", "SWE", "171.10.OMXS30"),
        ("^SSMI", "Swiss market Index", "CHE", "181.10.SMI"),
        ("^PSI20", "PSI 20", "PRT", "211.10.PSI20"),
        ("^BETI", "Bucharest BET Index", "ROU", "228.10.BET"),
    ],
    "Asia Pacific": [
        ("^N225", "Nikkei 225", "JPN", "132.10.100000018"),
        ("^HSI", "Hang Seng", "HKG", "134.10.HSI"),
        ("^AXJO", "S&P/ASX 200", "AUS", "146.10.XJO"),
        ("000001.SS", "Shanghai Composite", "CHN", "136.10.000001"),
        ("^BSESN", "BSE Sensex", "IND", "139.10.1"),
        ("^NSEI", "NIFTY 50", "IND", "138.10.NIFTY"),
        ("^KS11", "KOSPI", "KOR", "141.10.D0_001"),
        ("^KLSE", "KLCI", "MYS", "135.10.IDX0200"),
        ("^NZ50", "NZSE 50", "NZL", "147.10.NZ50"),
        ("IMOEX.ME", "MICEX Index", "RUS", "231.10.MICEXINDEXCF"),
        ("^STI", "Straits Times Index", "SGP", "151.10.FTSTI"),
        ("^SET.BK", "FTSE Thai SET", "THA", "145.10.!SET_IND"),
        ("^PSEI", "PSEi", "PHL", "142.10.PSEI"),
    ]
}


@app.route('/market.svc/GetWorldMarketData')
def get_world_market_data():
    result = {"wm": []}

    for region, symbols in YAHOO_SYMBOLS.items():
        items = []

        for symbol, name, country, idx_code in symbols:
            try:
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
                params = {"range": "1d", "interval": "1d"}
                response = requests.get(url, headers=HEADERS, params=params)
                response.raise_for_status()

                data = response.json()
                result_data = data["chart"]["result"][0]
                meta = result_data["meta"]
                close = result_data["indicators"]["quote"][0]["close"][-1]
                previous_close = meta["chartPreviousClose"]

                change = close - previous_close
                change_percent = (change / previous_close) * 100

                item = {
                    "ch": round(change, 3),
                    "chp": round(change_percent, 6),
                    "cntry": country,
                    "idx": idx_code,
                    "lvl": round(close, 3),
                    "nm": name,
                    "opn": 1 if close < previous_close else 2
                }

                items.append(item)

            except Exception as e:
                print(f"Error retrieving data for {symbol}: {e}")

        result["wm"].append({"rgn": region, "itms": items})

    return jsonify(result)



NEWSAPI_KEY = "914c2ec0b3034fffbe25f3ba4ca3f13f"  # 🔐 Replace with your actual key
CACHE_TTL = 300  # seconds
FEED_CACHE = {}
CACHE_LOCK = threading.Lock()

def get_newsapi_articles(category, language="en", country=None):
    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "apiKey": NEWSAPI_KEY,
        "category": category,
        "language": language,
        "pageSize": 100,
    }
    if country:
        params["country"] = country

    now = datetime.utcnow().timestamp()
    cache_key = f"{category}_{language}_{country}"
    with CACHE_LOCK:
        if cache_key in FEED_CACHE:
            cached_time, data = FEED_CACHE[cache_key]
            if now - cached_time < CACHE_TTL:
                return data

    resp = requests.get(url, params=params, verify=False)
    data = resp.json().get("articles", [])

    with CACHE_LOCK:
        FEED_CACHE[cache_key] = (now, data)

    return data



@app.route("/feed")
def combined_feed():
    # Parse query params
    category = request.args.get("category", "").lower()
    region = request.args.get("region", "").lower()
    section = request.args.get("section", "").lower()
    lang = request.args.get("lang", "en").lower()
    count = int(request.args.get("count", 50))

    # Use section as fallback if category is missing
    if not category and section:
        category = section

    # Auto-map rt_ prefix
    if category.startswith("rt_"):
        category = category[3:]
    elif region.startswith("rt_") and not category:
        category = region[3:]

    # Optional fallback: extract category from region if it looks like one
    if not category and region in [
        "business", "sports", "entertainment", "technology", "health", "science", "general"
    ]:
        category = region

    if not category:
        return "Missing category", 400

    # Auto-map region to ISO 3166-1 alpha-2 if valid
    country = region if len(region) == 2 else None

    articles = get_newsapi_articles(category, language=lang, country=country)

    # Generate RSS
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{category.title()} News Feed"
    ET.SubElement(channel, "generator").text = "NewsAPI Feed Generator"
    ET.SubElement(channel, "pubDate").text = format_datetime(datetime.utcnow())

    for article in articles[:count]:
        i = ET.SubElement(channel, "item")
        ET.SubElement(i, "title").text = article.get("title", "Untitled")
        ET.SubElement(i, "link").text = article.get("url", "")
        ET.SubElement(i, "description").text = article.get("description", "")
        published_at = article.get("publishedAt")
        if published_at:
            try:
                pub_dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            except:
                pub_dt = datetime.utcnow()
        else:
            pub_dt = datetime.utcnow()
        ET.SubElement(i, "pubDate").text = format_datetime(pub_dt)
        ET.SubElement(i, "source").text = article.get("source", {}).get("name", "NewsAPI")

    xml_bytes = ET.tostring(rss, encoding="utf-8", xml_declaration=True)
    return Response(xml_bytes, mimetype="application/rss+xml")

# Symbol mappings (legacy → Yahoo)
SYMBOL_MAP = {
    "FB": "META",
    "BRCD": "AVGO",
    "PMTC": "PTC",
    "ZNGA": "TTWO",
    "BV": "BVXV",
    "UBNT": "UI",
    "GOOG": "GOOGL"
}

# Yahoo symbols for indexes
INDEX_SYMBOLS = {
    "!DJI": "^DJI",
    "SPX": "^GSPC",
    "@CCO": "^IXIC",
    "!TOMX": "^RUT"
}

# Combined set of all equities to fetch
ALL_SYMBOLS = ["MSFT", "INTC", "FB", "CSCO", "ZNGA", "BV", "BRCD", "PMTC", "IIVI", "LQDT", "HELE", "UBNT"]

# Optional watchlist
WATCHLIST = ["MSFT", "MMM", "BA", "XOM", "F", "GE"]

# Static headers
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# Company names
COMPANY_NAMES = {
    "MSFT": "Microsoft Corporation",
    "INTC": "Intel Corporation",
    "FB": "Facebook",
    "CSCO": "Cisco Systems",
    "ZNGA": "Zynga Inc",
    "BV": "Bazaarvoice",
    "BRCD": "Brocade Communications Systems",
    "PMTC": "Parametric Technology Corporation",
    "IIVI": "II-VI Incorporated",
    "LQDT": "Liquidity Services",
    "HELE": "Helen of Troy Limited",
    "UBNT": "Ubiquiti Networks",
    "MMM": "3M Co",
    "BA": "Boeing Co",
    "XOM": "Exxon Mobil Corp",
    "F": "Ford Motor Co",
    "GE": "General Electric Co"
}


def fetch_yahoo_data(symbol):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        params = {"range": "1d", "interval": "1d"}
        response = requests.get(url, headers=HEADERS, params=params, timeout=5, verify=False)
        response.raise_for_status()
        data = response.json()
        meta = data["chart"]["result"][0]["meta"]

        last = meta.get("regularMarketPrice", 0)
        prev = meta.get("chartPreviousClose", 0)
        volume = meta.get("regularMarketVolume", 0)

        change = round(last - prev, 3) if prev else 0
        percent = round((change / prev) * 100, 6) if prev else 0

        return {
            "Lp": round(last, 3),
            "Ch": change,
            "Chp": percent,
            "V": volume,
            "Op": meta.get("regularMarketOpen"),
            "High": meta.get("regularMarketDayHigh"),
            "Low": meta.get("regularMarketDayLow"),
            "PrevClose": prev,
            "timestamp": meta.get("regularMarketTime")
        }
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return None


def build_entry(symbol, full_name, eqx="NAS", typ="E", pid="0P0000XXXX", st="1"):
    yahoo_symbol = SYMBOL_MAP.get(symbol, symbol)
    data = fetch_yahoo_data(yahoo_symbol)
    if not data:
        return None
    return {
        "Sym": symbol,
        "Eqsm": symbol,
        "Eqx": eqx,
        "Cmp": full_name,
        "Lp": data["Lp"],
        "Ch": data["Ch"],
        "Chp": data["Chp"],
        "V": data["V"],
        "Typ": typ,
        "St": st,
        "Pid": pid,
        "E1": "126",
        "E2": "19",
        "cmpLang": [{"d": True, "l": "en", "v": full_name}]
    }

def get_period_and_interval(chart_type):
    # Map your chartType param to Yahoo Finance period and interval params
    if chart_type == "d":
        return "1m", "7d"      # 1-minute intervals for last 7 days
    elif chart_type == "w":
        return "15m", "1mo"    # 15-minute intervals for last month
    elif chart_type == "m":
        return "1h", "3mo"     # 1-hour intervals for last 3 months
    elif chart_type == "y":
        return "1d", "1y"      # daily for last year
    else:
        return "1d", "1mo"     # default daily for 1 month

def interval_to_yf(interval):
    # Map your intervals to Yahoo Finance API intervals
    # (usually same as interval param in get_period_and_interval)
    return interval

def period_to_seconds(period):
    """
    Convert period string like '7d', '1mo', '1y', '1m', '1h' into seconds.
    Supports:
    - d = days
    - mo = months (approx 30 days)
    - y = years (approx 365 days)
    - h = hours
    - m = minutes
    """

    if not period:
        return 30 * 86400  # default 30 days in seconds

    import re

    # Match number + unit, e.g. '7d', '15m', '1mo', '1h', '1y'
    m = re.match(r"(\d+)([a-z]+)", period.lower())
    if not m:
        return 30 * 86400  # fallback default

    num = int(m.group(1))
    unit = m.group(2)

    if unit == 'd':
        return num * 86400
    elif unit == 'mo':
        return num * 30 * 86400
    elif unit == 'y':
        return num * 365 * 86400
    elif unit == 'h':
        return num * 3600
    elif unit == 'm':  # minutes
        return num * 60
    else:
        return 30 * 86400  # fallback default

    
@app.route("/Market.svc/ChartDataV5")
def chart_data_v5():
    symbols = request.args.get("symbols", "").strip()
    chart_type = request.args.get("chartType", "d").lower()
    is_eod = request.args.get("isEOD", "false").lower() == "true"

    old_to_new_map = {}
    try:
        with open("oldtonewtick.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or "," not in line:
                    continue
                new_sym, old_sym = line.split(",", 1)
                old_to_new_map[old_sym.strip()] = new_sym.strip()
    except Exception as e:
        return jsonify({"error": f"Failed to read symbol mapping file: {e}"}), 500

    if not symbols:
        input_syms = list(old_to_new_map.keys())
    else:
        input_syms = [s.strip() for s in symbols.split(",")]

    # Map only if symbol exists in txt, else use it as-is
    mapped_syms = [old_to_new_map.get(sym, sym) for sym in input_syms]
    resolved_syms = [resolve_symbol(sym) for sym in mapped_syms]

    interval, period = get_period_and_interval(chart_type)

    end_time = int(time.time())
    start_time = end_time - period_to_seconds(period)

    results = []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/115.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "en-US,en;q=0.9",
    }

    for orig_sym, yf_sym in zip(input_syms, resolved_syms):
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{yf_sym}"
               f"?symbol={yf_sym}&period1={start_time}&period2={end_time}&interval={interval}&includePrePost=false")

        try:
            r = requests.get(url, headers=headers, verify=False)
            r.raise_for_status()
            data = r.json()

            chart = data.get("chart", {})
            error = chart.get("error")
            if error:
                raise Exception(error.get("description", "Unknown Yahoo Finance API error"))

            result = chart.get("result")[0]

            timestamps = result.get("timestamp", [])
            indicators = result.get("indicators", {})
            quote = indicators.get("quote", [{}])[0]
            closes = quote.get("close", [])

            if not timestamps or not closes:
                results.append({
                    "EqTkr": orig_sym,
                    "Tkr": orig_sym,
                    "Series": [],
                    "Ct": interval,
                    "St": "",
                    "Ert": "",
                    "Fi": "",
                    "SecType": "10"
                })
                continue

            series = []
            for idx, (ts, close) in enumerate(zip(timestamps, closes)):
                if close is None:
                    continue
                series.append({"P": round(close, 2), "T": idx})

            start_dt = datetime.utcfromtimestamp(timestamps[0])
            end_dt = datetime.utcfromtimestamp(timestamps[-1])
            Et = end_dt.strftime("%Y-%m-%dT%H:%M:%S")
            St = start_dt.strftime("%Y-%m-%dT%H:%M:%S")

            last_close = closes[-1]
            prev_close = closes[-2] if len(closes) > 1 else last_close
            fi = f"{last_close:.2f}.{orig_sym}.yfinance"

            results.append({
                "Ct": interval,
                "EqTkr": orig_sym,
                "Ert": "126",
                "Et": Et,
                "Fi": fi,
                "SecType": "10",
                "Series": series,
                "St": St,
                "Tkr": orig_sym,
                "Ycp": round(prev_close, 2)
            })

        except Exception as e:
            results.append({
                "EqTkr": orig_sym,
                "Tkr": orig_sym,
                "error": str(e),
                "Series": [],
                "Ct": interval,
                "St": "",
                "Ert": "",
                "Fi": "",
                "SecType": "10"
            })

    return jsonify(results)

@app.route("/Market.svc/TodayEquityV3", methods=["GET"])
def today_equity():
    response = {   
        "Mov": [],
        "Rtd": [],
        "Wl": {"MFs": None, "Stks": []}
    }

    # Temporary lists for gainers, losers, actives
    gainers = []
    losers = []
    actives = []

    for symbol in ALL_SYMBOLS:
        name = COMPANY_NAMES.get(symbol, symbol)
        entry = build_entry(symbol, name)
        if not entry:
            continue

        chp = entry.get("Chp", 0)
        if chp > 0:
            gainers.append(entry)
        elif chp < 0:
            losers.append(entry)
        else:
            actives.append(entry)

    # Assemble into "Mov"
    response["Mov"].append({
        "A": actives,
        "G": gainers,
        "L": losers,
        "X": "19.1.MSTATS_NAS_L_MS"
    })

    # Indices
    index_names = {
        "!DJI": "DJ Industrial Average",
        "SPX": "S&P500 Index",
        "@CCO": "NASDAQ Composite",
        "!TOMX": "Russel 2000 Index"
    }

    for sym, yahoo_sym in INDEX_SYMBOLS.items():
        name = index_names.get(sym, sym)
        data = fetch_yahoo_data(yahoo_sym)
        if not data:
            continue
        response["Rtd"].append({
            "Sym": sym,
            "Eqsm": yahoo_sym,
            "Cmp": name,
            "Lp": data["Lp"],
            "Ch": data["Ch"],
            "Chp": data["Chp"],
            "V": data["V"],
            "Typ": "0",
            "St": "10",
            "E1": "126",
            "E2": "126",
            "cmpLang": [{"d": True, "l": "en", "v": name}],
            "Op": data.get("Op"),
            "Dh": data.get("High"),
            "Dl": data.get("Low"),
            "Pp": data.get("PrevClose"),
        })

    # Watchlist
    for symbol in WATCHLIST:
        name = COMPANY_NAMES.get(symbol, symbol)
        entry = build_entry(symbol, name)
        if entry:
            response["Wl"]["Stks"].append(entry)
    return jsonify(response)
 


YAHOO_SYMBOLS = {
    "gold": "GC=F",
    "silver": "SI=F",
    "crude oil": "CL=F"
}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
)

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Language": "en-US,en;q=0.9"
}

def fetch_yahoo_price(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=5, verify=False)
        data = resp.json()
        meta = data["chart"]["result"][0]["meta"]
        return {
            "price": meta["regularMarketPrice"],
            "prev_close": meta["chartPreviousClose"],
            "time": datetime.utcfromtimestamp(meta["regularMarketTime"]).strftime("%-I:%M %p UTC")
        }
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return None

def format_delta(price, prev):
    delta = price - prev
    perc = (delta / prev) * 100 if prev else 0
    arrow = "▲" if delta > 0 else "▼"
    return f"{arrow} {price:,.2f} {'+' if delta >= 0 else ''}{delta:,.2f} ({perc:+.2f}%)"

@app.route('/Market.svc/AppTileV2')
def market_tiles():
    locale = request.args.get("locale", "en-us").lower()
    lang_code = locale.split("-")[0]

    # Translate terms
    translator = GoogleTranslator(source="en", target=lang_code)
    try:
        gold_label = translator.translate("Gold")
        silver_label = translator.translate("Silver")
        oil_label = translator.translate("Crude Oil")
    except Exception:
        gold_label, silver_label, oil_label = "Gold", "Silver", "Crude Oil"

    # Fetch data
    gold = fetch_yahoo_price(YAHOO_SYMBOLS["gold"])
    silver = fetch_yahoo_price(YAHOO_SYMBOLS["silver"])
    oil = fetch_yahoo_price(YAHOO_SYMBOLS["crude oil"])

    # Validate all data
    if not all([gold, silver, oil]):
        return Response("Error fetching market data", status=500)

    # Format entries
    gold_text = format_delta(gold["price"], gold["prev_close"])
    silver_text = format_delta(silver["price"], silver["prev_close"])
    oil_text = format_delta(oil["price"], oil["prev_close"])

    # Generate XML
    root = etree.Element("tile")
    visual = etree.SubElement(root, "visual", version="2", lang=locale)

    # 310x310
    b1 = etree.SubElement(visual, "binding", template="TileSquare310x310TextList01", branding="logo")
    etree.SubElement(b1, "text", id="1").text = f"{gold_label}"
    etree.SubElement(b1, "text", id="2").text = gold_text
    etree.SubElement(b1, "text", id="3").text = gold["time"]
    etree.SubElement(b1, "text", id="4").text = f"{silver_label}"
    etree.SubElement(b1, "text", id="5").text = silver_text
    etree.SubElement(b1, "text", id="6").text = silver["time"]
    etree.SubElement(b1, "text", id="7").text = f"{oil_label}"
    etree.SubElement(b1, "text", id="8").text = oil_text
    etree.SubElement(b1, "text", id="9").text = oil["time"]

    # Wide 310x150
    b2 = etree.SubElement(visual, "binding", template="TileWide310x150Text08", branding="name")
    etree.SubElement(b2, "text", id="1").text = gold_label
    etree.SubElement(b2, "text", id="2").text = gold_text
    etree.SubElement(b2, "text", id="3").text = silver_label
    etree.SubElement(b2, "text", id="4").text = silver_text
    etree.SubElement(b2, "text", id="5").text = oil_label
    etree.SubElement(b2, "text", id="6").text = oil_text

    # Square 150x150
    b3 = etree.SubElement(visual, "binding", template="TileSquare150x150Text03", branding="name")
    etree.SubElement(b3, "text", id="1").text = gold_label
    etree.SubElement(b3, "text", id="2").text = silver_label
    etree.SubElement(b3, "text", id="3").text = oil_label

    xml_str = etree.tostring(root, pretty_print=True, xml_declaration=True, encoding="UTF-8")
    return Response(xml_str, mimetype="application/xml")


ACCUWEATHER_API_KEY = "43dde940b9f742238b90dba2c94c8a3f"  # Replace with your real API key

def get_background_image(icon_code: int) -> str:
    bg_map = {
        (1, 2): "01_02",
        (3, 4, 5): "03_04_05",
        (6, 7, 8): "06_07_08",
        (11,): "11",
        (12, 13, 19, 40): "12_13_19_40",
        (14,): "14",
        (15, 41, 42): "15_41_42",
        (16, 17): "16_17",
        (18,): "18",
        (19, 43): "19_43",
        (20, 21): "20_21",
        (22, 23, 44): "22_23_44",
        (24, 25, 26): "24_25_26",
        (29,): "29",
        (30, 31, 32, 34, 35, 36, 37): "30_31_32_34_35_36_37",
        (33,): "33",
        (38,): "38",
    }
    for keys, filename in bg_map.items():
        if icon_code in keys:
            return f"http://vortex.accuweather.com/adc2010/hostedpages/w8api/bg310x310/{filename}.jpg"
    return "http://vortex.accuweather.com/adc2010/hostedpages/w8api/bg310x310/01_02.jpg"


def fetch_weather_datasss(location_key, is_metric=True):
    try:
        # Current conditions API (always returns in both units)
        current_url = f"http://api.accuweather.com/currentconditions/v1/{location_key}?apikey={ACCUWEATHER_API_KEY}&details=true"
        current_resp = requests.get(current_url).json()[0]

        # Forecast URL uses `metric` flag
        forecast_url = f"http://api.accuweather.com/forecasts/v1/daily/5day/{location_key}?apikey={ACCUWEATHER_API_KEY}&details=true&metric={'true' if is_metric else 'false'}"
        forecast_resp = requests.get(forecast_url).json()

        # Alerts
        alerts_url = f"http://api.accuweather.com/alerts/v1/{location_key}?apikey={ACCUWEATHER_API_KEY}"
        alerts_resp = requests.get(alerts_url).json()

        today = forecast_resp["DailyForecasts"][0]
        tomorrow = forecast_resp["DailyForecasts"][1]

        # Pick the correct temperature unit
        temp_field = "Metric" if is_metric else "Imperial"

        return {
            "current_temp": current_resp["Temperature"][temp_field]["Value"],
            "weather_condition": current_resp["WeatherText"],
            "icon_code": current_resp["WeatherIcon"],
            "location": current_resp["Link"].split("/")[-2].replace("-", " ").title(),
            "high_temp": today["Temperature"]["Maximum"]["Value"],
            "low_temp": today["Temperature"]["Minimum"]["Value"],
            "today_description": today["Day"]["LongPhrase"],
            "tomorrow_high": tomorrow["Temperature"]["Maximum"]["Value"],
            "tomorrow_low": tomorrow["Temperature"]["Minimum"]["Value"],
            "tomorrow_description": tomorrow["Day"]["LongPhrase"],
            "alerts": alerts_resp if isinstance(alerts_resp, list) else []
        }
    except Exception as e:
        print(f"Weather fetch error: {e}")
        return None

@app.route("/w8api/livetile/forecast/1/en-us/<location_id>/<cityname>/<details>/WorldSat/<sam>")
def serve_actual_weather(location_id, cityname, details, sam):
    is_metric = details.lower() == "true"
    weather_data = fetch_weather_datasss(location_id, is_metric)

    if not weather_data:
        return "Error fetching weather data", 500

    decoded_cityname = urllib.parse.unquote_plus(cityname)
    icon_code = weather_data["icon_code"]
    weather_icon_url = f"https://vortex.accuweather.com/adc2010/hostedpages/w8api/icons80x80/{icon_code:02d}.png"
    background_url = get_background_image(icon_code)

    xml_template = '''<?xml version="1.0" encoding="utf-8"?>
<tile xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"> 
  <visual version="2" lang="en-us">
    <binding template="TileSquare150x150Block" branding="name">
      <text id="1">{current_temp}°</text>
      <text id="2">{location}</text>
    </binding>
    <binding template="TileWide310x150SmallImageAndText04" branding="name">
      <image id="1" src="{weather_icon_url}"/>
      <text id="1">{location}</text>
      <text id="2">Now: {current_temp}° {weather_condition} Today: {high_temp}/{low_temp}°</text>
    </binding>
    <binding template="TileSquare310x310BlockAndText02" branding="name">
      <image id="1" src="{accuweather_large}"/>
      <text id="1">{current_temp}°</text>
      <text id="2">{weather_condition}</text>
      <text id="3">{location}</text>
      <text id="4">Today: {high_temp}/{low_temp}°</text>
      <text id="5">{today_description}</text>
      <text id="6">Tomorrow: {tomorrow_high}/{tomorrow_low}°</text>
      <text id="7">{tomorrow_description}</text>
    </binding>
  </visual>
</tile>'''

    xml_filled = xml_template \
        .replace("{current_temp}", str(int(weather_data["current_temp"]))) \
        .replace("{location}", decoded_cityname) \
        .replace("{weather_icon_url}", weather_icon_url) \
        .replace("{weather_condition}", weather_data["weather_condition"]) \
        .replace("{high_temp}", str(int(weather_data["high_temp"]))) \
        .replace("{low_temp}", str(int(weather_data["low_temp"]))) \
        .replace("{today_description}", weather_data["today_description"]) \
        .replace("{tomorrow_high}", str(int(weather_data["tomorrow_high"]))) \
        .replace("{tomorrow_low}", str(int(weather_data["tomorrow_low"]))) \
        .replace("{tomorrow_description}", weather_data["tomorrow_description"]) \
        .replace("{accuweather_large}", background_url)

    return Response(xml_filled, mimetype="application/xml")

@app.route("/w8api/livetile/forecast/2/<lang>/<location_id>/<cityname>/<details>/WorldSat/<sam>")
def serve_weather_secondary(lang, location_id, cityname, details, sam):
    is_metric = details.lower() == "true"
    weather_data = fetch_weather_datasss(location_id, is_metric)
    if not weather_data:
        return "Error fetching weather data", 500

    icon_code = weather_data["icon_code"]
    background_url = get_background_image(icon_code)

    decoded_cityname = urllib.parse.unquote_plus(cityname)

    forecast_url = f"https://api.accuweather.com/forecasts/v1/daily/5day/{location_id}"
    params = {
        "apikey": ACCUWEATHER_API_KEY,
        "language": lang,
        "details": "true",
        "metric": is_metric
    }

    try:
        response = requests.get(forecast_url, params=params, timeout=5, verify=False)
        response.raise_for_status()
        data = response.json()
        headline_text = data.get("Headline", {}).get("Text", f"Weather update for {decoded_cityname}")
    except Exception as e:
        return f"Error fetching forecast headline: {str(e)}", 500

    xml = f'''<?xml version="1.0" encoding="utf-8"?>
<tile xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<visual version="2" lang="{lang}">
  <binding template="TileSquare150x150Text04" branding="name">
    <text id="1">{headline_text}</text>
  </binding>
  <binding template="TileWide310x150Text03" branding="name">
    <text id="1">{headline_text}</text>
  </binding>
  <binding template="TileSquare310x310ImageAndTextOverlay01" branding="name">
    <image id="1" src="{background_url}"/>
    <text id="1">{headline_text}</text>
  </binding>
</visual>
</tile>'''

    return Response(xml, mimetype="application/xml")


def lookup_feed_url(itunes_id):
    lookup_url = f"https://itunes.apple.com/lookup?id={itunes_id}"
    r = requests.get(lookup_url, timeout=10, verify=False)
    data = r.json()
    if data.get("resultCount", 0) > 0:
        return data["results"][0].get("feedUrl")
    return None

@app.route("/v3.2/en-US/music/hub/podcast/")
def zune_podcast_feed():
    genre = request.args.get("genre", "1310")  # default genre: Technology
    limit = int(request.args.get("limit", "10"))
    country = request.args.get("country", "us")

    rss_url = f"https://itunes.apple.com/{country}/rss/toppodcasts/limit={limit}/genre={genre}/json"
    try:
        r = requests.get(rss_url, timeout=10, verify=False)
        podcasts = r.json()["feed"]["entry"]

        editorial_items_xml = []
        media_items_xml = []
        seq = 1
        for podcast in podcasts:
            title = escape(podcast["title"]["label"])
            itunes_id = podcast["id"]["attributes"]["im:id"]
            feed_url = lookup_feed_url(itunes_id)
            if not feed_url:
                continue
            image_url = podcast.get("im:image", [])[-1]["label"] if podcast.get("im:image") else ""

            editorial_id = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, str(itunes_id))}"
            image_id = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, str(itunes_id) + '-img')}"
            background_image_id = image_id  # same as image id for simplicity

            # editorial item block
            editorial_items_xml.append(f"""
            <editorialItem>
                <id>{editorial_id}</id>
                <link>
                    <type>Podcast</type>
                    <target>{itunes_id}</target>
                </link>
                <title>{title}</title>
                <text>{escape(podcast.get('summary', {}).get('label', ''))}</text>
                <sequenceNumber>{seq}</sequenceNumber>
                <image>
                    <id>{image_id}</id>
                </image>
                <backgroundImage>
                    <id>{background_image_id}</id>
                </backgroundImage>
            </editorialItem>
            """)

            # media item block (defines the image URL)
            media_items_xml.append(f"""
            <media>
                <id>{image_id}</id>
                <uri>{escape(image_url)}</uri>
                <format>jpg</format>
                <height>300</height>
                <width>300</width>
            </media>
            """)

            seq += 1

        now_iso = datetime.utcnow().isoformat() + "Z"

        # Full XML
        xml = f"""<?xml version="1.0" encoding="utf-8"?>
<a:feed xmlns:a="http://www.w3.org/2005/Atom"
    xmlns:os="http://a9.com/-/spec/opensearch/1.1/"
    xmlns="http://schemas.zune.net/catalog/music/2007/10">
    <a:link rel="self" type="application/atom+xml" href="/v3.2/en-US/music/hub/podcast" />
    <a:updated>{now_iso}</a:updated>
    <a:title type="text">podcast</a:title>
    <a:id>podcast</a:id>
    <templates>
        <template>
            <mimeType>application/uix</mimeType>
            <templateName>PodcastHub</templateName>
        </template>
    </templates>
    <a:entry>
        <a:link rel="alternate" type="application/atom+xml" href="/v3.2/en-US/music/collection/features/podcastList" />
        <a:updated>{now_iso}</a:updated>
        <a:title type="text">List Of Items</a:title>
        <a:id>urn:uuid:podcastlist-{uuid.uuid4()}</a:id>
        <index>1</index>
        <link>
            <type>FeatureCollection</type>
            <target>PODCASTLIST</target>
        </link>
        <editorialItems>
            {''.join(editorial_items_xml)}
        </editorialItems>
    </a:entry>
    <a:author>
        <a:name>Microsoft Corporation</a:name>
    </a:author>
    <mediaItems>
        {''.join(media_items_xml)}
    </mediaItems>
</a:feed>
"""
        return Response(xml, mimetype="application/atom+xml")
    except Exception as e:
        return f"Error: {str(e)}", 500


def lookup_feed_url(itunes_id):
    lookup_url = f"https://itunes.apple.com/lookup?id={itunes_id}"
    r = requests.get(lookup_url, timeout=10, verify=False)
    data = r.json()
    if data.get("resultCount", 0) > 0:
        result = data["results"][0]
        return {
            "feedUrl": result.get("feedUrl"),
            "artwork": result.get("artworkUrl600"),
            "author": result.get("artistName", "Unknown Author"),
            "title": result.get("trackName", result.get("collectionName", "Podcast")),
            "summary": result.get("collectionCensoredName", "")
        }
    return None

@app.route("/v3.2/en-US/podcast/<podcast_id>")
def podcast_detail(podcast_id):
    try:
        feed_info = lookup_feed_url(podcast_id)
        if not feed_info or not feed_info.get("feedUrl"):
            return "Feed not found", 404

        feed = feedparser.parse(feed_info["feedUrl"])
        now_iso = datetime.utcnow().isoformat() + "Z"

        podcast_title = escape(feed_info["title"])
        podcast_summary = escape(feed.feed.get("subtitle", feed.feed.get("description", feed_info["summary"])))
        podcast_image = escape(feed_info["artwork"] or feed.feed.get("image", {}).get("href", ""))
        podcast_author = escape(feed_info["author"])
        podcast_uuid = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, podcast_id)}"
        image_id = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, podcast_id + '-img')}"

        entries_xml = []
        media_items_xml = []

        for idx, entry in enumerate(feed.entries[:20], 1):
            entry_id = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, entry.get('link', '') + str(idx))}"
            title = escape(entry.get("title", "Untitled"))
            summary = escape(entry.get("summary", entry.get("description", "")))
            media_url = entry.get("enclosures", [{}])[0].get("href", "")
            duration = entry.get("itunes_duration", "")

            entries_xml.append(f"""
            <a:entry>
                <a:id>{entry_id}</a:id>
                <a:title type="text">{title}</a:title>
                <a:updated>{now_iso}</a:updated>
                <a:content type="text">{summary}</a:content>
                <link>
                    <type>PodcastEpisode</type>
                    <target>{media_url}</target>
                </link>
                <media>
                    <uri>{media_url}</uri>
                    <format>mp3</format>
                    <duration>{duration}</duration>
                </media>
            </a:entry>
            """)

        if podcast_image:
            media_items_xml.append(f"""
            <media>
                <id>{image_id}</id>
                <uri>{podcast_image}</uri>
                <format>jpg</format>
                <height>600</height>
                <width>600</width>
            </media>
            """)

        xml = f"""<?xml version="1.0" encoding="utf-8"?>
<a:feed xmlns:a="http://www.w3.org/2005/Atom"
        xmlns:os="http://a9.com/-/spec/opensearch/1.1/"
        xmlns="http://schemas.zune.net/catalog/music/2007/10">
    <a:id>{podcast_uuid}</a:id>
    <a:title type="text">{podcast_title}</a:title>
    <a:updated>{now_iso}</a:updated>
    <a:author>
        <a:name>{podcast_author}</a:name>
    </a:author>
    <link>
        <type>Podcast</type>
        <target>{podcast_id}</target>
    </link>
    <a:subtitle>{podcast_summary}</a:subtitle>
    <image>
        <id>{image_id}</id>
    </image>
    {''.join(entries_xml)}
    <mediaItems>
        {''.join(media_items_xml)}
    </mediaItems>
</a:feed>
"""
        return Response(xml, mimetype="application/atom+xml")
    except Exception as e:
        return f"Error: {str(e)}", 500    


@app.route("/v3.2/<string:locale>/podcast")
def podcast_passthrough(locale: str):
    podcast_url: str = request.args.get('url')
    try:
        response = requests.get(podcast_url, timeout=10, verify=False)
        response.raise_for_status()
        return Response(response.content, mimetype="application/rss+xml")
    except requests.RequestException as e:
        return Response(f"Error fetching podcast: {str(e)}", status=502)


GENRE_NAMESPACE = uuid.NAMESPACE_URL
ITUNES_GENRES_URL = "https://itunes.apple.com/WebObjects/MZStoreServices.woa/ws/genres"

# Global caches
itunes_podcast_genres = {}
uuid_to_genre_id = {}

def load_podcast_genres():
    global itunes_podcast_genres, uuid_to_genre_id
    try:
        r = requests.get(ITUNES_GENRES_URL, timeout=10, verify=False)
        genres_json = r.json()
        itunes_podcast_genres = genres_json.get("26", {}).get("subgenres", {})
        uuid_to_genre_id.clear()
        for gid in itunes_podcast_genres.keys():
            u = str(uuid.uuid5(GENRE_NAMESPACE, gid))
            uuid_to_genre_id[u] = gid
        print(f"Loaded {len(itunes_podcast_genres)} podcast genres")
    except Exception as e:
        print(f"Error loading podcast genres: {e}")

load_podcast_genres()

@app.route("/v3.2/en-US/podcastCategories/")
def podcast_categories():
    try:
        now_iso = datetime.utcnow().isoformat() + "Z"

        editorial_items_xml = []
        seq = 1
        for genre_id, genre_info in itunes_podcast_genres.items():
            title = escape(genre_info.get("name", "Unknown"))
            editorial_id = f"urn:uuid:{uuid.uuid5(GENRE_NAMESPACE, genre_id)}"
            image_id = f"urn:uuid:{uuid.uuid5(GENRE_NAMESPACE, genre_id + '-img')}"
            background_image_id = image_id

            editorial_items_xml.append(f"""
            <editorialItem>
                <id>{editorial_id}</id>
                <link>
                    <type>PodcastCategory</type>
                    <target>{genre_id}</target>
                </link>
                <title>{title}</title>
                <sequenceNumber>{seq}</sequenceNumber>
                <image>
                    <id>{image_id}</id>
                </image>
                <backgroundImage>
                    <id>{background_image_id}</id>
                </backgroundImage>
            </editorialItem>
            """)
            seq += 1

        xml = f"""<?xml version="1.0" encoding="utf-8"?>
<a:feed xmlns:a="http://www.w3.org/2005/Atom"
    xmlns:os="http://a9.com/-/spec/opensearch/1.1/"
    xmlns="http://schemas.zune.net/catalog/music/2007/10">
    <a:link rel="self" type="application/atom+xml" href="/v3.2/en-US/podcastCategories/" />
    <a:updated>{now_iso}</a:updated>
    <a:title type="text">Podcast Categories</a:title>
    <a:id>podcastCategories</a:id>
    <templates>
        <template>
            <mimeType>application/uix</mimeType>
            <templateName>PodcastCategoryHub</templateName>
        </template>
    </templates>
    <a:entry>
        <a:link rel="alternate" type="application/atom+xml" href="/v3.2/en-US/podcastCategories/list" />
        <a:updated>{now_iso}</a:updated>
        <a:title type="text">List Of Podcast Categories</a:title>
        <a:id>urn:uuid:podcastCategoriesList-{uuid.uuid4()}</a:id>
        <index>1</index>
        <link>
            <type>PodcastCategoryCollection</type>
            <target>PODCASTCATEGORIES</target>
        </link>
        <editorialItems>
            {''.join(editorial_items_xml)}
        </editorialItems>
    </a:entry>
    <a:author>
        <a:name>Microsoft Corporation</a:name>
    </a:author>
</a:feed>"""

        return Response(xml, mimetype="application/atom+xml")
    except Exception as e:
        return f"Error: {str(e)}", 500


@app.route("/v3.2/en-US/podcastCategories/<category_uuid>/podcasts/")
def podcasts_by_category(category_uuid):
    orderby = request.args.get("orderby", "subscriptionRank")
    limit = request.args.get("limit", "10")
    country = "us"

    # Lowercase and strip urn:uuid: prefix if present for lookup
    if category_uuid.startswith("urn:uuid:"):
        clean_uuid = category_uuid[9:].lower()
    else:
        clean_uuid = category_uuid.lower()

    genre_id = uuid_to_genre_id.get(clean_uuid)
    if not genre_id:
        return f"Error: Unknown podcast category UUID: {category_uuid}", 404

    rss_url = f"https://itunes.apple.com/{country}/rss/toppodcasts/limit={limit}/genre={genre_id}/json"

    try:
        r = requests.get(rss_url, timeout=10, verify=False)
        feed = r.json().get("feed", {})
        podcasts = feed.get("entry", [])

        now_iso = datetime.utcnow().isoformat() + "Z"

        editorial_items_xml = []
        seq = 1
        for podcast in podcasts:
            podcast_id = podcast["id"]["attributes"]["im:id"]
            title = escape(podcast["im:name"]["label"])
            podcast_uuid = uuid.uuid5(GENRE_NAMESPACE, podcast_id)
            podcast_uuid_str = f"urn:uuid:{podcast_uuid}"

            images = podcast.get("im:image", [])
            image_url = escape(images[-1]["label"]) if images else ""

            editorial_items_xml.append(f"""
            <editorialItem>
                <id>{podcast_uuid_str}</id>
                <link>
                    <type>Podcast</type>
                    <target>{podcast_id}</target>
                </link>
                <title>{title}</title>
                <sequenceNumber>{seq}</sequenceNumber>
                <image>
                    <id>{podcast_uuid_str}-img</id>
                </image>
                <backgroundImage>
                    <id>{podcast_uuid_str}-img</id>
                </backgroundImage>
            </editorialItem>
            """)
            seq += 1

        xml = f"""<?xml version="1.0" encoding="utf-8"?>
<a:feed xmlns:a="http://www.w3.org/2005/Atom"
    xmlns:os="http://a9.com/-/spec/opensearch/1.1/"
    xmlns="http://schemas.zune.net/catalog/music/2007/10">
    <a:link rel="self" type="application/atom+xml" href="/v3.2/en-US/podcastCategories/{category_uuid}/podcasts/" />
    <a:updated>{now_iso}</a:updated>
    <a:title type="text">Podcasts for Category {escape(itunes_podcast_genres[genre_id]['name'])}</a:title>
    <a:id>urn:uuid:{uuid.uuid4()}</a:id>
    <index>1</index>
    <link>
        <type>PodcastCollection</type>
        <target>{category_uuid}</target>
    </link>
    <editorialItems>
        {''.join(editorial_items_xml)}
    </editorialItems>
    <a:author>
        <a:name>Microsoft Corporation</a:name>
    </a:author>
</a:feed>"""

        return Response(xml, mimetype="application/atom+xml")

    except Exception as e:
        return f"Error: {str(e)}", 500


@app.route("/cg/v7/<lang>/news/VideosTest.js")
def news_videos_pano(lang):
    import requests
    from flask import jsonify
    from datetime import datetime, timedelta
    import uuid

    def legacy_utctime(minutes_offset=0):
        epoch = datetime(1, 1, 1)
        now = datetime.utcnow() + timedelta(minutes=minutes_offset)
        ticks = int((now - epoch).total_seconds() * 10**7)
        return ticks

    video_url = MSN_VIDEO_FEED_URL.format(lang=lang)

    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0"
    }

    try:
        # Fetch video feed
        resp_videos = requests.get(video_url, headers=headers, timeout=5, verify=False)
        resp_videos.raise_for_status()
        video_data = resp_videos.json()
        videos = video_data.get("subCards", [])[:30]  # Limit to 30

        now_ticks = legacy_utctime()

        def build_video_entity(v, index_offset):
            img = v.get("images", [{}])[0]
            return {
                "content": {
                    "abstract": v.get("abstract", ""),
                    "headline": v.get("title", ""),
                    "publicationDate": {
                        "published": {
                            "utcoffset": -180,
                            "utctime": legacy_utctime(-index_offset * 7)
                        }
                    },
                    "source": {
                        "favicon": v.get("provider", {}).get("logoUrl", ""),
                        "name": v.get("provider", {}).get("name", "")
                    }
                },
                "destination": f"//application/view?entitytype=video&contentId={uuid.uuid4()}",
                "image": {
                    "altText": v.get("title", ""),
                    "caption": v.get("abstract", ""),
                    "images": [
                        {
                            "height": img.get("height", 432),
                            "name": "original",
                            "url": img.get("url", ""),
                            "width": img.get("width", 768)
                        },
                        {
                            "height": 86,
                            "name": "lowRes",
                            "url":  img.get("url", ""),
                            "width": 154
                        }
                    ]
                },
                "templateClass": "V1"
            }

        # Split into 3 groups
        featured_videos = [build_video_entity(v, i) for i, v in enumerate(videos[:10])]
        business_videos = [build_video_entity(v, i + 10) for i, v in enumerate(videos[10:20])]
        money_videos = [build_video_entity(v, i + 20) for i, v in enumerate(videos[20:30])]

        clusters = []

        if featured_videos:
            clusters.append({
                "entityList": {
                    "categoryName": "Featured",
                    "collectionId": "videos_featured",
                    "entities": featured_videos
                },
                "lastModified": {"utctime": now_ticks},
                "type": "EntityList"
            })

        if business_videos:
            clusters.append({
                "entityList": {
                    "categoryName": "Business",
                    "collectionId": "videos_business",
                    "entities": business_videos
                },
                "lastModified": {"utctime": now_ticks},
                "type": "EntityList"
            })

        if money_videos:
            clusters.append({
                "entityList": {
                    "categoryName": "Money",
                    "collectionId": "videos_money",
                    "entities": money_videos
                },
                "lastModified": {"utctime": now_ticks},
                "type": "EntityList"
            })

        return jsonify({
            "clusters": clusters,
            "lastModified": {"utctime": now_ticks},
            "version": 1
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


bg_map = {
    "1": "http://i.ibb.co/dwFyzcbp/31.jpg",         # Sunny → 31
    "2": "http://i.ibb.co/dwFyzcbp/31.jpg",         # Mostly Sunny → 31
    "3": "http://i.ibb.co/0RMxqwB1/26.jpg",         # Partly Sunny → 26
    "4": "http://i.ibb.co/0RMxqwB1/26.jpg",         # Intermittent Clouds → 26
    "5": "http://i.ibb.co/1GFMpv62/29.jpg",         # Hazy Sunshine → 29
    "6": "http://i.ibb.co/0RMxqwB1/26.jpg",         # Mostly Cloudy → 26
    "7": "http://i.ibb.co/qFL7DTGR/27.jpg",         # Cloudy → 27
    "8": "http://i.ibb.co/Z1tyF92B/19.jpg",         # Dreary / Overcast → 19
    "9": "http://i.ibb.co/gLN5F132/20b.jpg",        # Fog → 20b
    "10": "http://i.ibb.co/BHDkNZnh/40.jpg",        # Showers → 40
    "11": "http://i.ibb.co/W4jWJgGN/5b.jpg",        # Mostly Cloudy w/ Showers → 5b
    "12": "http://i.ibb.co/S47Wvd2P/11b.jpg",       # Partly Sunny w/ Showers → 11b
    "13": "http://i.ibb.co/pBLTvrc8/1.jpg",         # Thunderstorms → 1
    "14": "http://i.ibb.co/jppmYZj/1b.jpg",         # Mostly Cloudy w/ T-Storms → 1b
    "15": "http://i.ibb.co/pBLTvrc8/1.jpg",         # Partly Sunny w/ T-Storms → 1
    "16": "http://i.ibb.co/BHDkNZnh/40.jpg",        # Rain → 40
    "17": "http://i.ibb.co/60Bb4StX/20.jpg",        # Flurries → 20
    "18": "http://i.ibb.co/gLN5F132/20b.jpg",       # Mostly Cloudy w/ Flurries → 20b
    "19": "http://i.ibb.co/ZpMnH0vG/20c.jpg",       # Partly Sunny w/ Flurries → 20c
    "20": "http://i.ibb.co/0ySBQT66/5.jpg",         # Snow → 5
    "21": "http://i.ibb.co/zhxP353j/7.jpg",         # Mostly Cloudy w/ Snow → 7
    "22": "http://i.ibb.co/W4jWJgGN/5b.jpg",        # Ice → 5b
    "23": "http://i.ibb.co/gLN5F132/20b.jpg",       # Sleet → 20b
    "24": "http://i.ibb.co/JgxB6P2/19b.jpg",        # Freezing Rain → 19b
    "25": "http://i.ibb.co/LDycBJMQ/19c.jpg",       # Rain and Snow Mixed → 19c
    "26": "http://i.ibb.co/dwFyzcbp/31.jpg",        # Hot → 31
    "27": "http://i.ibb.co/fVMqMFQb/17.jpg",        # Cold → 17
    "28": "http://i.ibb.co/qFytSFK0/31b.jpg",       # Windy → 31b
    "29": "http://i.ibb.co/qFytSFK0/31b.jpg",       # Clear Night → 31b
    "30": "http://i.ibb.co/G3kBtDM8/27b.jpg",       # Mostly Clear Night → 27b
    "31": "http://i.ibb.co/N6dxpc9T/29b.jpg",       # Partly Cloudy Night → 29b
    "32": "http://i.ibb.co/27wMnRx8/23.jpg",        # Intermittent Clouds Night → 23
    "33": "http://i.ibb.co/Fk4yR036/34-33.jpg",     # Hazy Moonlight → 34_33
    "34": "http://i.ibb.co/Fk4yR036/34-33.jpg",     # Mostly Cloudy Night → 34_33
    "35": "http://i.ibb.co/84LvVMP1/25b.jpg",       # Partly Cloudy w/ Showers Night → 25b
    "36": "http://i.ibb.co/BHDkNZnh/40.jpg",        # Mostly Cloudy w/ Showers Night → 40
    "37": "http://i.ibb.co/pBLTvrc8/1.jpg",         # Partly Cloudy w/ T-Storms Night → 1
    "38": "http://i.ibb.co/jppmYZj/1b.jpg",         # Mostly Cloudy w/ T-Storms Night → 1b
    "39": "http://i.ibb.co/Kz0zqQC4/12.jpg",        # Mostly Cloudy w/ Flurries Night → 12
    "40": "http://i.ibb.co/N6xPVTBk/12b.jpg",       # Mostly Cloudy w/ Snow Night → 12b
    "41": "http://i.ibb.co/YF9WLn3T/43.jpg",        # Partly Cloudy w/ Flurries Night → 43
    "42": "http://i.ibb.co/vCB5V5Ht/44.jpg",        # Mostly Clear → 44
    "43": "http://i.ibb.co/YF9WLn3T/43.jpg",        # Partly Cloudy → 43
    "44": "http://i.ibb.co/vCB5V5Ht/44.jpg",        # Mostly Cloudy → 44
    "50": "http://i.ibb.co/BHDkNZnh/40.jpg"         # Default Rain → 40
}    

def fetch_weather_data(lat, lon, unit="C", lang="en", mkt="en-US"):
    from flask import url_for
    import requests

    api_key = "j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo"
    units = "Metric" if unit.upper() == "C" else "Imperial"

    try:
        current_url = (
            f"https://api.msn.com/weather/current?apikey={api_key}"
            f"&lat={lat}&lon={lon}&units={units}&mkt={mkt}&setlang={lang}"
        )
        current_resp = requests.get(current_url, timeout=10, verify=False)
        current_resp.raise_for_status()
        current_json = current_resp.json()

        value_list = current_json.get("value", [])
        if not value_list:
            raise ValueError("No 'value' in current weather response")

        responses_list = value_list[0].get("responses", [])
        if not responses_list:
            raise ValueError("No 'responses' in current weather response")

        response = responses_list[0]
        weather_list = response.get("weather", [])
        if not weather_list:
            raise ValueError("No 'weather' in current weather response")

        current_weather = weather_list[0]
        current_conditions = current_weather.get("current", {})
        location = response.get("source", {}).get("location", {}).get("Name", "Unknown")

        icon_code_raw = str(current_conditions.get("icon", "0"))
        mapped_icon = icon_map.get(icon_code_raw, "31")

        # Map to background image using bg_map
        msn_weather_large = bg_map.get(icon_code_raw, bg_map.get("1"))  # Fallback to sunny bg if unknown

        # Icon URL (55x55)
        icon_url = f"http://127.0.0.1/icon_map/msn/55x55/{mapped_icon}.png"

        # Alerts
        alerts_raw = current_weather.get("alerts", [])
        alerts = []
        for alert in alerts_raw:
            alerts.append({
                "id": alert.get("id"),
                "title": alert.get("title"),
                "event": alert.get("event"),
                "eventName": alert.get("eventName"),
                "shortCap": alert.get("shortCap"),
                "severity": alert.get("severity"),
                "significance": alert.get("significance"),
                "weatherwarnprovider": alert.get("credit") or alert.get("provider") or "Unknown",
                "description": alert.get("safetyGuide") or alert.get("desc") or ""
            })

        return {
            "current_temp": round(current_conditions.get("temp", 0)),
            "location": location,
            "weather_icon_url": icon_url,
            "msn_weather_large": msn_weather_large,
            "weather_condition": current_conditions.get("cap") or "--",
            "today_description": current_conditions.get("cap") or "--",
            "high_temp": round(current_conditions.get("temp", 0)),
            "low_temp": round(current_conditions.get("dewPt", 0)),
            "tomorrow_high": "--",
            "tomorrow_low": "--",
            "tomorrow_description": "--",
            "alerts": alerts
        }

    except Exception as e:
        print(f"MSN Weather API error: {e}")
        return None


def safe_round(value):
    try:
        return str(round(float(value)))
    except (TypeError, ValueError):
        return "--"

def fetch_weather_datas(lat, lon, unit="C", lang="en", mkt="en-US"):
    try:
        json_url = (
            f"https://api.msn.com/weather/overview"
            f"?apikey=j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo"
            f"&lat={lat}&lon={lon}&units={'metric' if unit.upper() == 'C' else 'imperial'}"
            f"&mkt={mkt}&setlang={lang}"
        )

        response = requests.get(json_url, timeout=10, verify=False)
        response.raise_for_status()

        data = response.json()
        weather_data = data["value"][0]["responses"][0]["weather"][0]

        current = weather_data.get("current", {})
        forecast = weather_data.get("forecast", {}).get("days", [])

        current_temp = safe_round(current.get("temp"))
        current_text = current.get("cap", "--")
        location = weather_data.get("location", {}).get("name", "Unknown")

        icon_code = str(current.get("icon", "31"))
        mapped_icon = icon_map.get(icon_code, "31")

        today = forecast[0] if len(forecast) > 0 else {}
        tomorrow = forecast[1] if len(forecast) > 1 else {}

        today_high = safe_round(today.get("high"))
        today_low = safe_round(today.get("low"))
        today_desc = today.get("cap", "--")

        tomorrow_high = safe_round(tomorrow.get("high"))
        tomorrow_low = safe_round(tomorrow.get("low"))
        tomorrow_desc = tomorrow.get("cap", "--")

        icon_url = f"http://127.0.0.1/icon_map/msn/55x55/{mapped_icon}.png"
        panorama_code = mapped_icon.split("_")[0].replace("b", "").replace("c", "").zfill(2)
        panorama_url = f"http://127.0.0.1/icon_map/msn/panoramabackgrounds/{panorama_code}.jpg"

        return {
            "current_temp": current_temp,
            "location": location,
            "weather_icon_url": icon_url,
            "msn_weather_large": panorama_url,
            "weather_condition": current_text,
            "today_description": today_desc,
            "high_temp": today_high,
            "low_temp": today_low,
            "tomorrow_high": tomorrow_high,
            "tomorrow_low": tomorrow_low,
            "tomorrow_description": tomorrow_desc
        }

    except (requests.RequestException, KeyError, IndexError, ValueError) as e:
        print(f"MSN Weather API error: {e}")
        return None

@app.route("/appex/DesktopTile/LiveTileSecondPage")
def live_tile_second_page():
    icon_map = {
        "1": "31", "2": "31", "3": "26", "4": "26", "5": "29", "6": "26", "7": "27",
        "8": "19", "9": "20b", "10": "40", "11": "5b", "12": "11b", "13": "1", "14": "1b",
        "15": "1", "16": "40", "17": "20", "18": "20b", "19": "20c", "20": "5", "21": "7",
        "22": "5b", "23": "20b", "24": "19b", "25": "19c", "26": "31", "27": "17", "28": "31b",
        "29": "31b", "30": "27b", "31": "29b", "32": "23", "33": "34_33", "34": "34_33",
        "35": "25b", "36": "40", "37": "1", "38": "1b", "39": "12", "40": "12b", "41": "43",
        "42": "44", "43": "43", "44": "44", "50": "40"
    }

    def fetch_fallback_icon(lat, lon, lang, unit):
        api_url = (
            f"https://api.msn.com/weather/current"
            f"?apikey=j5i4gDqHL6nGYwx5wi5kRhXjtf2c5qgFX9fzfk0TOo"
            f"&lat={lat}&lon={lon}&units={'metric' if unit=='C' else 'imperial'}"
            f"&mkt={lang}&setlang={lang}"
        )
        try:
            resp = requests.get(api_url, timeout=5, verify=False)
            resp.raise_for_status()
            data = resp.json()
            weather = data["value"][0]["responses"][0]["weather"][0]["current"]
            icon_code = str(weather.get("icon", "31"))
            icon_filename = icon_map.get(icon_code, "31")
            return {
                "current_temp": str(weather.get("temp", "--")),
                "weather_condition": weather.get("cap", "--"),
                "weather_icon_url": f"http://127.0.0.1/icon_map/msn/55x55/{icon_filename}.png",
                "msn_weather_large": f"http://127.0.0.1/icon_map/msn/panoramabackgrounds/{icon_filename}.jpg"
            }
        except Exception as e:
            print(f"[MSN JSON API fallback error] {e}")
            return {
                "current_temp": "--",
                "weather_condition": "--",
                "weather_icon_url": "http://127.0.0.1/icon_map/msn/55x55/31.png",
                "msn_weather_large": "http://127.0.0.1/icon_map/msn/panoramabackgrounds/31.jpg"
            }

    def msn_tile_weather(lat, lon, unit="C", lang="en-US"):
        url = f"https://weather.service.msn.com/data.aspx?weadegreetype={unit}&culture={lang}&weasearchstr=lat={lat};lon={lon}&src=outlook"
        try:
            response = requests.get(url, timeout=5, verify=False)
            response.raise_for_status()
            root = ET.fromstring(response.content)

            weather = root.find(".//weather")
            current = weather.find("current") if weather is not None else None
            forecast = weather.findall("forecast") if weather is not None else []

            current_code = current.attrib.get("skycode") if current is not None else None
            if not current_code:
                fallback = fetch_fallback_icon(lat, lon, lang, unit)
                return fallback

            icon_filename = icon_map.get(current_code, "31")
            return {
                "current_temp": current.attrib.get("temperature", "--"),
                "weather_condition": current.attrib.get("skytext", "--"),
                "weather_icon_url": f"http://127.0.0.1/icon_map/msn/55x55/{icon_filename}.png",
                "msn_weather_large": f"http://127.0.0.1/icon_map/msn/panoramabackgrounds/{icon_filename}.jpg",
                "high_temp": forecast[0].attrib.get("high", "--") if forecast else "--",
                "low_temp": forecast[0].attrib.get("low", "--") if forecast else "--",
                "today_description": forecast[0].attrib.get("skytextday", "--") if forecast else "--",
                "tomorrow_high": forecast[1].attrib.get("high", "--") if len(forecast) > 1 else "--",
                "tomorrow_low": forecast[1].attrib.get("low", "--") if len(forecast) > 1 else "--",
                "tomorrow_description": forecast[1].attrib.get("skytextday", "--") if len(forecast) > 1 else "--"
            }
        except Exception as e:
            print(f"[MSN XML fallback error] {e}")
            return fetch_fallback_icon(lat, lon, lang, unit)

    # Parse query
    lang = request.args.get("lang", "en-US")
    unit = request.args.get("tempunit", "C")

    cities = [
        ("city", "latitude", "longitude"),
        ("fav1Name", "fav1Lat", "fav1Long"),
        ("fav2Name", "fav2Lat", "fav2Long"),
        ("fav3Name", "fav3Lat", "fav3Long")
    ]

    weather_blocks = []
    for city_name_key, lat_key, lon_key in cities:
        name = request.args.get(city_name_key, "Unknown")
        lat = request.args.get(lat_key)
        lon = request.args.get(lon_key)

        if lat and lon:
            data = msn_tile_weather(lat, lon, unit, lang)
            data["location"] = name
            weather_blocks.append(data)

    while len(weather_blocks) < 4:
        weather_blocks.append({
            "current_temp": "--",
            "location": "Unknown",
            "weather_icon_url": "http://127.0.0.1/icon_map/msn/55x55/31.png",
            "msn_weather_large": "http://127.0.0.1/icon_map/msn/panoramabackgrounds/31.jpg",
            "weather_condition": "--",
            "today_description": "--",
            "high_temp": "--",
            "low_temp": "--",
            "tomorrow_high": "--",
            "tomorrow_low": "--",
            "tomorrow_description": "--"
        })

    # XML output
    xml = ['<?xml version="1.0" encoding="utf-8"?>']
    xml.append('<tile xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">')
    xml.append(f'<visual version="2" lang="{lang}">')

    # TileSquare150x150Block (first city only)
    xml.append('<binding template="TileSquare150x150Block" branding="name">')
    xml.append(f'<text id="1">{weather_blocks[0]["current_temp"]}°</text>')
    xml.append(f'<text id="2">{weather_blocks[0]["location"]}</text>')
    xml.append('</binding>')

    # TileWide310x150SmallImageAndText04
    xml.append('<binding template="TileWide310x150SmallImageAndText04" branding="name">')
    xml.append(f'<image id="1" src="{weather_blocks[0]["weather_icon_url"]}"/>')
    xml.append(f'<text id="1">{weather_blocks[0]["location"]}</text>')
    xml.append(f'<text id="2">Now: {weather_blocks[0]["current_temp"]}° {weather_blocks[0]["weather_condition"]} '
               f'Today: {weather_blocks[0]["high_temp"]}/{weather_blocks[0]["low_temp"]}°</text>')
    xml.append('</binding>')

    # TileSquare310x310SmallImagesAndTextList02
    xml.append('<binding template="TileSquare310x310SmallImagesAndTextList02" branding="name">')
    for i, block in enumerate(weather_blocks[:3], start=1):
        xml.append(f'<image id="{i}" src="{block["msn_weather_large"]}"/>')
        xml.append(f'<text id="{i}">{block["current_temp"]}° - {block["location"]}</text>')
    xml.append(f'<text id="4">Today: {weather_blocks[0]["high_temp"]}/{weather_blocks[0]["low_temp"]}°</text>')
    xml.append(f'<text id="5">{weather_blocks[0]["today_description"]}</text>')
    xml.append(f'<text id="6">Tomorrow: {weather_blocks[0]["tomorrow_high"]}/{weather_blocks[0]["tomorrow_low"]}°</text>')
    xml.append(f'<text id="7">{weather_blocks[0]["tomorrow_description"]}</text>')
    xml.append('</binding>')

    xml.append('</visual>')
    xml.append('</tile>')

    return Response("\n".join(xml), mimetype="application/xml")\



def generate_tile_xmls(weather_data, lang):
    has_alert = bool(weather_data.get("alerts"))

    if has_alert:
        first_alert = weather_data["alerts"][0]
        advisory = first_alert.get("shortCap") or first_alert.get("eventName") or first_alert.get("event") or "Alerta"
        weatherwarnprovider = first_alert.get("weatherwarnprovider", "Unknown")
        advisory_description = first_alert.get("description") or ""

        warning_line = ""
        if advisory_description:
            warning_line = f"{advisory}   from {weatherwarnprovider}: {advisory_description}"

        return f'''<?xml version="1.0" encoding="utf-8"?>
<tile xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <visual version="2" lang="{lang}">
    <binding template="TileSquare150x150PeekImageAndText01" branding="name">
      <image id="1" src="{weather_data['weather_icon_url']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">{weather_data['high_temp']}°/{weather_data['low_temp']}°</text>
    </binding>
    <binding template="TileWide310x150SmallImageAndText02" branding="name">
      <image id="1" src="{weather_data['weather_icon_url']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">{weather_data['high_temp']}°/{weather_data['low_temp']}°</text>
    </binding>
    <binding template="TileSquare310x310ImageAndTextOverlay02" branding="name">
      <image id="1" src="{weather_data['msn_weather_large']}"/>
      <text id="1">{weather_data['current_temp']}° {weather_data['weather_condition']} {weather_data['location']}</text>
      <text id="2">{warning_line}</text> 
    </binding>
  </visual>
</tile>''', 200, {'Content-Type': 'application/xml'}

    else:
        return f'''<?xml version="1.0" encoding="utf-8"?>
<tile xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <visual version="2" lang="{lang}">
    <binding template="TileSquare150x150PeekImageAndText01" branding="name">
      <image id="1" src="{weather_data['weather_icon_url']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">{weather_data['high_temp']}°/{weather_data['low_temp']}°</text>
    </binding>
    <binding template="TileWide310x150SmallImageAndText02" branding="name">
      <image id="1" src="{weather_data['weather_icon_url']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">{weather_data['high_temp']}°/{weather_data['low_temp']}°</text>
    </binding>
    <binding template="TileSquare310x310BlockAndText02" branding="name">
      <image id="1" src="{weather_data['msn_weather_large']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">Hoje:</text>
      <text id="5">{weather_data['high_temp']}°/{weather_data['low_temp']}° {weather_data['today_description']}</text>
      <text id="6">Amanhã:</text>
      <text id="7">{weather_data['tomorrow_high']}°/{weather_data['tomorrow_low']}° {weather_data['tomorrow_description']}</text>
    </binding>
  </visual>
</tile>''', 200, {'Content-Type': 'application/xml'}


# --- Main Weather Tile Routes ---
@app.route("/appex/DesktopTile/LiveTileV2")
def serve_msn_weather_tile():
    lat = request.args.get("latitude")
    lon = request.args.get("longitude")
    unit_param = request.args.get("tempUnit", "c").upper()
    lang = request.args.get("lang", "en")
    mkt = request.args.get("mkt", "en-US")

    if not lat or not lon:
        return "Missing latitude or longitude", 400

    unit = "C" if unit_param == "C" else "F"
    weather_data = fetch_weather_data(lat, lon, unit, lang, mkt)
    if not weather_data:
        return "Weather fetch error", 500

    return generate_tile_xmls(weather_data, lang)


@app.route("/WeatherService.svc/LiveTileV2")
def serve_msn_weather_tilevtwo():
    lat = request.args.get("lat")
    lon = request.args.get("long")
    unit_param = request.args.get("unit", "c").upper()
    lang = request.args.get("lang", "en")
    mkt = request.args.get("mkt", "en-US")

    if not lat or not lon:
        return "Missing latitude or longitude", 400

    unit = "C" if unit_param == "C" else "F"
    weather_data = fetch_weather_data(lat, lon, unit, lang, mkt)
    if not weather_data:
        return "Weather fetch error", 500

    return generate_tile_xmls(weather_data, lang)

 

@app.route("/appex/DesktopTile/PinnedTileV2")
def serve_msn_weather_pinnedv222():
    city = request.args.get("city", "")
    unit = request.args.get("unit", "C")
    lang = request.args.get("lang", "en")
    mkt = request.args.get("mkt", "en-US")
    lat = request.args.get("latitude")
    lon = request.args.get("longitude")

    if not lat or not lon:
        return "Missing latitude or longitude", 400

    weather_data = fetch_weather_data(lat, lon, unit, lang, mkt)
    if not weather_data:
        return "Error fetching weather data", 500

    xml_template = f'''<?xml version="1.0" encoding="utf-8"?>
<tile xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <visual version="2" lang="{lang}">
    <binding template="TileSquare150x150PeekImageAndText01" branding="name">
      <image id="1" src="{weather_data['weather_icon_url']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">{weather_data['high_temp']}°/{weather_data['low_temp']}°</text>
    </binding>
    <binding template="TileWide310x150SmallImageAndText02" branding="name">
      <image id="1" src="{weather_data['weather_icon_url']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">{weather_data['high_temp']}°/{weather_data['low_temp']}°</text>
    </binding>
    <binding template="TileSquare310x310BlockAndText02" branding="name">
      <image id="1" src="{weather_data['msn_weather_large']}"/>
      <text id="1">{weather_data['current_temp']}°</text>
      <text id="2">{weather_data['location']}</text>
      <text id="3">{weather_data['weather_condition']}</text>
      <text id="4">Hoje:</text>
      <text id="5">{weather_data['high_temp']}°/{weather_data['low_temp']}° {weather_data['today_description']}</text>
      <text id="6">Amanhã:</text>
      <text id="7">{weather_data['tomorrow_high']}°/{weather_data['tomorrow_low']}° {weather_data['tomorrow_description']}</text>
    </binding>
  </visual>
</tile>'''

    return Response(xml_template, mimetype="application/xml")


# --- Static Icon Routes ---
@app.route("/icon_map/msn/55x55/<icon_name>")
def serve_weather_icon(icon_name):
    return send_from_directory(os.path.join("static", "icon_map", "msn", "89x89"), icon_name)    
     
@app.route("/icon_map/msn/panoramabackgrounds/<bg_name>")
def serve_panorama_background(bg_name):
    dir_path = os.path.join("static", "icon_map", "msn", "panoramaBackgrounds")
    file_path = os.path.join(dir_path, bg_name)
    return send_from_directory(dir_path, bg_name)



@app.route("/SkiBeachService.svc/NearbyResorts")
def nearby_resorts():
    lat = request.args.get("lat")
    lon = request.args.get("lon")
    unit = request.args.get("unit", "C")
    lang = request.args.get("lang", "PT-BR")
    countrycode = request.args.get("countrycode", "GB")
    version = request.args.get("Client-AppVersion", "3.0.4.214")

    response = {
        "resorts": [],
        "unit": unit,
        "IsFRE": False,
        "Displayunit": 2,
        "IsCCMinimized": True,
        "WeatherBlob": "",
        "LocationConfidence": {},
        "IsPersonalizationEnabled": True,
        "Version": 0,
        "Url": "",
        "Image": "",
        "Description": "",
        "AdditionalType": "",
        "Name": "",
        "SatoriId": "",
        "LastUpdatedAt": 635944263774738993,
        "bond_meta": "Microsoft.Bing.Weather.Weather",
        "Place": {
            "EntityYPID": "",
            "BingPlacesId": "",
            "Version": 0,
            "Url": "",
            "Image": "",
            "Description": "aaaaaaaaaaaaaa",
            "AdditionalType": "",
            "Name": "aaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "SatoriId": "",
            "LastUpdatedAt": 0,
            "bond_meta": "Microsoft.Bing.CommonProfile.Place"
        },
        "City": "West Midlands",
        "State": "England",
        "CountryRegion": "United Kingdom",
        "PostalCode": "",
        "PostOfficeBoxNumber": "",
        "StreetAddress": "",
        "LocationTypeId": "West Midlands, England, United Kingdom",
        "ISOCode": countrycode,
        "LocationType": 1,
        "GridId": 0,
        "TimeZoneId": "",
        "DesignatedMarketArea": "",
        "EntityType": "",
        "QuadKey": "",
        "EntityId": "",
        "EntityUrl": "",
        "Neighborhood": "",
        "DataLocale": "",
        "Landmarks": []
    }

    return jsonify(response)


INTEREST_IDS_PATH = "foodanddrinkinterestids.txt"
BASE_FEED_URL = (
    "https://assets.msn.com/service/news/feed/pages/channelfeed?"
    "InterestIds={interest_id}&activityId=30B7DD00-6FFF-4C07-A7C2-5AA851D88441"
    "&apikey=0QfOX3Vn51YCzitbLaRkTTBadtWpgTN8NZLW0C1SEM&cm={lang}&it=web"
    "&memory=8&ocid=social-peregrine&scn=ANON&timeOut=2000"
    "&user=m-31438E9A21C9613A37BC9B2C209E6070"
)

def get_interest_id(market):
    market = market.lower()
    fallback_id = None
    if not os.path.exists(INTEREST_IDS_PATH):
        return None

    with open(INTEREST_IDS_PATH, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) == 2:
                lang_code, interest_id = parts
                if lang_code == "en-us":
                    fallback_id = interest_id
                if lang_code == market:
                    return interest_id
    return fallback_id

def fetch_msn_feed(url):
    try:
        response = requests.get(url, timeout=5, verify=False)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"[MSN FEED ERROR] {e}")
        return None

def extract_slideshow_items(json_data):
    """Returns the first valid image URL from th.bing.com and its title from slideshow cards."""
    sections = json_data.get('sections', [])
    for section in sections:
        if section.get('template') == 'channeltop':
            for card in section.get('cards', []):
                if card.get('type') == 'slideshow':
                    title = card.get('title', '').strip()
                    for image in card.get('images', []):
                        image_url = image.get('url', '').strip()
                        if image_url.startswith("https://th.bing.com") and title:
                            return image_url, title
    return None, None


def escape_attr(s):
    """Escape string for XML attributes."""
    if not isinstance(s, str):
        return ''
    return html.escape(s.strip(), quote=True)

def create_tile_xml(image_url, title, lang_code="en-us"):
    lang_code = lang_code.lower()

    tile_xml = f"""<tile>
  <visual version="2" lang="{escape(lang_code)}">
    <binding template="TileSquare150x150PeekImageAndText04">
      <image id="1" src="{escape(image_url)}" alt="{escape(title)}"/>
      <text id="1">{escape(title)}</text>
    </binding>
    <binding template="TileWide310x150PeekImage03">
      <image id="1" src="{escape(image_url)}" alt="{escape(title)}"/>
      <text id="1">{escape(title)}</text>
    </binding>
    <binding template="TileSquare310x310ImageAndTextOverlay01">
      <image id="1" src="{escape(image_url)}" alt="{escape(title)}"/>
      <text id="1">{escape(title)}</text>
    </binding>
  </visual>
</tile>"""
    return tile_xml

@app.route('/api/feed/', methods=['GET'])
def livetile_feed():
    market = request.args.get('market', 'en-us').lower()
    view = request.args.get('view-name', '').lower()
    name = request.args.get('name', '').lower()

    if view != 'data' or name != 'livetile':
        return Response(
            "<error>Invalid parameters. Use view-name=data and name=livetile</error>",
            status=400,
            content_type='application/xml'
        )

    interest_id = get_interest_id(market)
    if not interest_id:
        return Response(
            f"<error>No interest ID found for market '{market}'</error>",
            status=404,
            content_type='application/xml'
        )

    lang_code = market.split("-")[0]
    feed_url = BASE_FEED_URL.format(interest_id=interest_id, lang=market)
    msn_data = fetch_msn_feed(feed_url)
    if not msn_data:
        return Response(
            "<error>Failed to fetch MSN feed</error>",
            status=500,
            content_type='application/xml'
        )

    # Extract image and title separately (not as a dict)
    image_url, title = extract_slideshow_items(msn_data)
    if not image_url or not title:
        return Response(
            "<error>No valid slideshow items found</error>",
            status=404,
            content_type='application/xml'
        )

    tile_xml = create_tile_xml(image_url, title, lang_code)
    return Response(tile_xml, content_type='application/xml')

    
if __name__ == "__main__":
    app.run(debug=True, port=80)    

