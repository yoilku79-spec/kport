"""Call KPort tools over plain REST (no key)."""
import json
import urllib.parse
import urllib.request


def kport(tool, **args):
    url = f"https://kport.ai/api/tools/{tool}?" + urllib.parse.urlencode(args)
    req = urllib.request.Request(url, headers={"User-Agent": "kport-example/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


print(kport("romanize", text="홍길동", mode="name"))
print(kport("vat", amount=110000))
