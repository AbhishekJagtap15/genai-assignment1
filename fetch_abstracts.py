import urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

IDS = {
    "pair1_a": "1708.05031", "pair1_b": "2005.09683",
    "pair2_a": "2012.07436", "pair2_b": "2205.13504",
    "pair3_a": "2206.07682", "pair3_b": "2304.15004",
}
NS = {"a": "http://www.w3.org/2005/Atom"}
Path("papers").mkdir(exist_ok=True)

for name, aid in IDS.items():
    url = f"http://export.arxiv.org/api/query?id_list={aid}"
    xml = urllib.request.urlopen(url).read()
    entry = ET.fromstring(xml).find("a:entry", NS)
    title = " ".join(entry.find("a:title", NS).text.split())
    abstract = " ".join(entry.find("a:summary", NS).text.split())
    Path(f"papers/{name}.txt").write_text(f"Title: {title}\n\nAbstract: {abstract}\n")
    print(f"{name}: {title}")