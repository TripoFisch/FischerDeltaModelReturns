from agencies import get, search, urlencode

targets = [
    "orgid:GQhSReJEO6f7tsvy street",
    "orgid:GQhSReJEO6f7tsvy rail",
    "National Levee Database Levee Lines",
    "California Delta levees DWR",
]


def search_maps():
    for i, q in enumerate(targets):
        try:
            data = get(
                search
                + urlencode(dict(q=q + ' type:"Feature Service"', num=45, f="json")),
                "network" + str(i) + ".json",
            )
            print(q, data["total"])
            for v in data["results"][:8]:
                print(
                    v["id"],
                    v["title"][:54],
                    v["orgId"] if "orgId" in v else v["owner"][:25],
                    str(v.get("url"))[:132],
                )
        except (OSError, AssertionError, ValueError) as e:
            print(e)


if __name__ == "__main__":
    search_maps()
