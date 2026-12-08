#!/usr/bin/env python3
import urllib.request
import xml.etree.ElementTree as ET
import json
import sys

URL = "https://feeds.bbci.co.uk/news/world/rss.xml"

def clean_text(s):
    if not s:
        return ""
    s = s.replace("<![CDATA[", "").replace("]]>", "").strip()
    s = s.replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'").replace("&apos;", "'").replace("&lt;", "<").replace("&gt;", ">")
    return s.strip()

def fetch_rss():
    items = []
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Widgetwick/1.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            content = resp.read()
            root = ET.fromstring(content)
            for item in root.findall(".//item"):
                title_elem = item.find("title")
                desc_elem = item.find("description")
                title = clean_text(title_elem.text) if title_elem is not None and title_elem.text else ""
                desc = clean_text(desc_elem.text) if desc_elem is not None and desc_elem.text else ""
                if len(title) > 6 and title != "BBC News":
                    items.append({"title": title, "desc": desc})
                if len(items) >= 20:
                    break
    except Exception as e:
        # Fallback offline items if network is unavailable
        items = [
            {"title": "Global merchant ships report calm seas on international trade routes", "desc": "Trade caravans and merchant fleets continue regular voyages across the eastern sea."},
            {"title": "Astronomers record bright meteor shower visible across northern hemisphere", "desc": "Stargazers and travelers witnessed streaks of emerald light across the night sky."},
            {"title": "Harvest festivals reported with record yields across neighboring valleys", "desc": "Farmers celebrate bountiful grain and apple harvests as autumn draws to a close."}
        ]
    return items

if __name__ == "__main__":
    print(json.dumps(fetch_rss()))
