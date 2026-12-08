import scrapy
from shici.items import ShiciItem


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        rows = response.xpath("//div[@class='typecont']//span")[:10]
        for row in rows:
            # 每首诗都要新建一个Item。
            item = ShiciItem()
            item["name"] = row.xpath("a/text()").get()
            author = row.xpath("text()").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            item["author"] = author

            # 补将结构化结果交给Scrapy的关键字。
            yield item
